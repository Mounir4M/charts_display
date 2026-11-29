#!/usr/bin/env python3
"""Aligne le script (réf. d'orthographe) sur les groupes de souffle de l'audio.
Hypothèse : Btissam suit le script dans l'ordre. DP : chaque groupe prend k mots consécutifs ; coût = écart au débit attendu
− récompense des mots reconnus (Whisper small par groupe + large-v3 par bloc) ; des mots du script peuvent être sautés (écart)."""
import sys, json, re, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textmatch import sim, norm
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
script = [l.strip() for l in open("/root/.claude/uploads/29b04220-f704-5971-b0c5-87dcdde2b909/d2ab92d8-script_decryptshop_bordeaux.md").read().split("\n") if l.strip()]
SW = []   # (mot, ligne)
for li, l in enumerate(script):
    for w in re.split(r"\s+", re.sub(r"[،,.:؟?!…«»\"“”]", "", l)):
        if w: SW.append((w, li + 1))
N = len(SW)
G = json.load(open(os.path.join(Wk, "groups.json"))); S = json.load(open(os.path.join(Wk, "small.json"))); D = json.load(open(os.path.join(Wk, "large_dense.json")))
def toks(t): return [w for w in re.split(r"\s+", re.sub(r"[\"“”.,،؟?!…]", "", t)) if len(norm(w)) >= 2]
A = [toks(s["text"]) for s in S]; M = len(G)
chunk_of = {}; chunk_words = {}
for c in D:
    for g in c["groups"]: chunk_of[g] = c["chunk"]
    chunk_words[c["chunk"]] = toks(c["text"])
# similarités mots ASR (groupe) × mots du script
simG = [np.array([[sim(a, w) for (w, _) in SW] for a in A[i]]) if A[i] else np.zeros((0, N)) for i in range(M)]
simC = {c: np.array([[sim(a, w) for (w, _) in SW] for a in cw]) for c, cw in chunk_words.items()}
present = {c: (m.max(0) >= 0.72) if len(m) else np.zeros(N, bool) for c, m in simC.items()}   # mots du script probablement présents dans le bloc
LAM = 1.8; KMAX = 22; SKIP = 0.9
# ancres sûres (mots-clés reconnus sans ambiguïté par les deux modèles) : groupe → début de ligne du script
def idx_of(line, word):
    return [i for i, (w, l) in enumerate(SW) if l == line and norm(w) == norm(word)][0]
ANCHORS = {2: idx_of(3, "أول"), 9: idx_of(4, "ولكن"), 17: idx_of(5, "قرّبي"), 21: idx_of(6, "ثاني"), 32: idx_of(11, "ثالث"), 53: idx_of(14, "سجّلي")}
dur = [b - a for a, b in G]
def cost(i, j, k):
    d = dur[i]; exp = LAM * d; sd = 0.7 + 0.35 * exp
    c = 0.5 * ((k - exp) / sd) ** 2
    if k > 0:
        m = simG[i]
        if m.shape[0]:
            span = m[:, j:j + k]; best = span.max(1); c -= 1.6 * np.clip(best - 0.45, 0, None).sum()
        pr = present.get(chunk_of.get(i), None)
        if pr is not None: c += 0.10 * (k - pr[j:j + k].sum()) - 0.25 * pr[j:j + k].sum()
    return c
INF = 1e18
f = np.full((M + 1, N + 1), INF); f[0, 0] = 0; bt = {}
for i in range(M + 1):
    # sauts de mots du script (non prononcés) : j -> j+1 sur la même ligne i
    if i > 0 or True:
        for j in range(N):
            if f[i, j] < INF and f[i, j] + SKIP < f[i, j + 1]: f[i, j + 1] = f[i, j] + SKIP; bt[(i, j + 1)] = ("skip", i, j)
    if i == M: break
    for j in range(N + 1):
        if f[i, j] >= INF: continue
        if i in ANCHORS and j != ANCHORS[i]: continue
        for k in range(0, min(KMAX, N - j) + 1):
            c = f[i, j] + cost(i, j, k)
            if c < f[i + 1, j + k]: f[i + 1, j + k] = c; bt[(i + 1, j + k)] = ("take", i, j, k)
# fin : tout le reste du script peut être sauté
best = (INF, None)
for j in range(N + 1):
    c = f[M, j] + SKIP * (N - j)
    if c < best[0]: best = (c, j)
j = best[1]; i = M; spans = [None] * M; skipped = list(range(j, N))
while (i, j) != (0, 0):
    t = bt[(i, j)]
    if t[0] == "skip": skipped.append(t[2]); j = t[2]
    else: spans[t[1]] = (t[2], t[2] + t[3]); i, j = t[1], t[2]
out = []
for gi in range(M):
    a, b = spans[gi]; words = []
    for wi in range(a, b):
        w, li = SW[wi]; ev = 0.0
        if simG[gi].shape[0]: ev = max(ev, float(simG[gi][:, wi].max()))
        c = chunk_of.get(gi)
        if c is not None and len(simC[c]): ev = max(ev, float(simC[c][:, wi].max()) * 0.95)
        words.append({"w": w, "line": li, "idx": wi, "ev": round(ev, 2)})
    out.append({"g": gi, "start": G[gi][0], "end": G[gi][1], "asr": S[gi]["text"], "words": words})
json.dump({"groups": out, "skipped": sorted(skipped), "script_words": [{"w": w, "line": l} for w, l in SW]}, open(os.path.join(Wk, "aligned_script.json"), "w"), ensure_ascii=False, indent=1)
tot = sum(len(o["words"]) for o in out); print(f"mots du script placés : {tot}/{N} ; sautés : {len(skipped)}")
for o in out:
    txt = " ".join(w["w"] for w in o["words"])
    print(f"{o['g']:3d} {o['start']:6.1f}s {o['end']-o['start']:4.1f}s | {txt[:70]}")
