#!/usr/bin/env python3
"""Horodatage mot par mot à l'intérieur de chaque groupe de souffle (estimation : débit ∝ longueur du mot, recalage sur micro-pauses et creux d'énergie)
puis liste de montage (EDL). Sorties : work/words_timed.json, work/edl.json"""
import sys, os, json, re, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vad import load, envelope
from textmatch import norm
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
x, sr = load(os.path.join(Wk, "clean_16k.wav")); db, hop = envelope(x, sr); dbs = np.convolve(db, np.ones(5) / 5, "same"); peak = np.percentile(db, 95)
A = json.load(open(os.path.join(Wk, "aligned_script.json")))
def weight(w):
    n = norm(w)
    return max(1.5, (len(n) * 0.75 if re.match(r"[A-Za-z]", n) else len(n)) + 0.5)
words = []
for g in A["groups"]:
    ws = g["words"]
    if not ws: continue
    a, b = g["start"], g["end"]; ia, ib = int(a / hop), int(b / hop)
    seg = dbs[ia:ib]; voiced = seg > peak - 30
    # micro-pauses internes
    pauses = []; s = None
    for i, v in enumerate(seg > peak - 24):
        if not v and s is None: s = i
        if v and s is not None:
            if (i - s) * hop >= 0.07 and s > 8 and len(seg) - i > 8: pauses.append((a + s * hop, a + i * hop))
            s = None
    wts = np.array([weight(w["w"]) for w in ws]); cum = np.concatenate([[0], np.cumsum(wts)]); n = len(ws)
    vt = np.concatenate([[0], np.cumsum(voiced) * hop]); tot = vt[-1]
    bounds = [a]
    for j in range(1, n):
        target = tot * cum[j] / cum[-1]; ii = int(np.searchsorted(vt, target)); bt = a + min(ii, len(seg)) * hop
        near = [(abs((p0 + p1) / 2 - bt), (p0 + p1) / 2) for p0, p1 in pauses if abs((p0 + p1) / 2 - bt) < 0.22 and p1 - p0 >= 0.08]
        if near: bt = min(near)[1]
        else:
            c = int((bt - a) / hop); lo, hi = max(c - 8, 0), min(c + 9, len(seg)); bt = a + (lo + int(np.argmin(seg[lo:hi]))) * hop
        bounds.append(bt)
    bounds.append(b)
    for j in range(1, len(bounds)):                   # croissance stricte, largeur mini 0,12 s
        if bounds[j] < bounds[j - 1] + 0.12: bounds[j] = min(bounds[j - 1] + 0.12, b)
    for j, w in enumerate(ws):
        words.append({"w": w["w"], "line": w["line"], "idx": w["idx"], "ev": w["ev"], "g": g["g"], "start": round(float(bounds[j]), 3), "end": round(float(max(bounds[j + 1], bounds[j] + 0.1)), 3)})
json.dump(words, open(os.path.join(Wk, "words_timed.json"), "w"), ensure_ascii=False, indent=1)
# ---- EDL : segments conservés (groupes avec ≥ 1 mot du script), fusion des pauses courtes, marges de respiration
PRE, POST, MERGE = 0.10, 0.14, 0.55
KEEP_ADLIB = lambda g: (g["end"] - g["start"]) >= 1.0          # paroles hors script de plus de 1 s : conservées (non sous-titrées), le reste = hésitations / faux départs
keep = [(g["start"], g["end"], g["g"]) for g in A["groups"] if g["words"] or KEEP_ADLIB(g)]
drop = [(g["start"], g["end"], g["g"], g["asr"]) for g in A["groups"] if not (g["words"] or KEEP_ADLIB(g))]
segs = []
for a, b, gi in keep:
    if segs and a - segs[-1][1] < MERGE: segs[-1][1] = b; segs[-1][2].append(gi)
    else: segs.append([a, b, [gi]])
edl = []; t_out = 0.0
for k, (a, b, gis) in enumerate(segs):
    sa = max(0.0, a - PRE); sb = b + POST
    if k > 0: sa = max(sa, segs[k - 1][1] + POST)          # pas de chevauchement avec la coupe précédente
    if k + 1 < len(segs): sb = min(sb, segs[k + 1][0] - PRE)
    d = sb - sa; edl.append({"src_in": round(sa, 3), "src_out": round(sb, 3), "t_out": round(t_out, 3), "dur": round(d, 3), "groups": gis}); t_out += d
json.dump({"edl": edl, "dropped": [{"start": a, "end": b, "g": g, "asr": t} for a, b, g, t in drop], "duration": round(t_out, 3)}, open(os.path.join(Wk, "edl.json"), "w"), ensure_ascii=False, indent=1)
print(f"{len(words)} mots horodatés ; {len(edl)} segments conservés ; durée montée {t_out:.1f} s (source 235,2 s) ; groupes sans mot du script écartés : {len(drop)}")
for d in drop: print(f"   écarté g{d[2]:2d} {d[0]:6.1f}-{d[1]:6.1f}s  « {d[3]} »")
