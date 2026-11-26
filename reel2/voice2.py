#!/usr/bin/env python3
"""Épisode 02 — montage de la voix off :
1) supprime les silences superflus (début, fin, longues pauses) SANS couper de mot : seules des portions de silence sont retirées,
   avec une pause résiduelle naturelle (0,16 à 0,32 s) ;
2) insère la signature vocale de l'épisode 1 (« White Friday sans regret… avec IN&OUT », même voix) après l'accroche, précédée de la place du mini-jingle ;
3) recale les horodatages mot par mot sur la nouvelle piste.
Sorties : voiceover_ep2_v2.wav, sync/words2.json, sync/timing2.json"""
import os, json, subprocess, wave, numpy as np
R = os.path.dirname(os.path.abspath(__file__))
SR = 48000
def load(path):
    tmp = path + ".tmp48.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "1", tmp], check=True)
    with wave.open(tmp) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    os.remove(tmp); return x
def write(path, x):
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

voice = load(os.path.join(R, "voiceover_src.mp4"))
ep1 = load(os.path.join(R, "..", "reel", "voiceover.m4a"))
W = json.load(open(os.path.join(R, "sync", "words_orig.json")))
ep1w = [w for w in json.load(open(os.path.join(R, "..", "reel", "sync", "words.json"))) if 6.1 <= w["start"] < 9.45]

# ---- 1) silences à retirer (intervalles de l'enregistrement d'origine)
HEAD_KEEP = 0.10; TAIL_KEEP = 0.45
SIG_CUT = (7.17, 7.62)                       # remplacé par jingle + signature (comme splice_voice.py)
cuts = []
cuts.append((0.0, max(0.0, W[0]["start"] - HEAD_KEEP)))
for a, b in zip(W, W[1:]):
    gap = b["start"] - a["end"]
    if gap >= 0.25 and not (a["end"] < SIG_CUT[1] and b["start"] > SIG_CUT[0]):
        target = 0.32 if gap >= 0.70 else 0.22 if gap >= 0.40 else 0.16
        cuts.append((a["end"] + target / 2, b["start"] - target / 2))
cuts.append((W[-1]["end"] + TAIL_KEEP, len(voice) / SR))
# garde-fou : on ne retire que du silence (énergie faible), jamais de parole
def rms(a, b): seg = voice[int(a * SR):int(b * SR)]; return float(np.sqrt((seg ** 2).mean()) + 1e-9)
speech_ref = np.sqrt((voice ** 2).mean())
safe = []
for a, b in cuts:
    if b - a < 0.02: continue
    if rms(a, b) > 0.06 * speech_ref * 3: print("  intervalle non silencieux ignoré : %.2f-%.2f (rms %.4f)" % (a, b, rms(a, b))); continue
    safe.append((a, b))
cuts = sorted(safe + [SIG_CUT])
print("silences retirés :", len(cuts) - 1, "intervalles ; total %.2f s" % sum(b - a for a, b in cuts if (a, b) != SIG_CUT))

# ---- 2) construction de la piste
jingle_gap, after_gap = 0.60, 0.12
sig0, sig1 = 6.10, 9.42
sig = ep1[int(sig0 * SR):int(sig1 * SR)].copy()
def fade(x, a=0.03, b=0.05):
    x = x.copy(); n1, n2 = int(a * SR), int(b * SR); x[:n1] *= np.linspace(0, 1, n1); x[-n2:] *= np.linspace(1, 0, n2); return x
sig = fade(sig)
pieces = []; pos = 0.0; out_t = 0.0; removed = []   # removed: (début d'origine, durée retirée nette, insertion éventuelle)
xf = int(0.008 * SR)
def piece(a, b): return voice[int(a * SR):int(b * SR)].copy()
mapping = []   # (t_orig_start, t_new_start) pour chaque morceau conservé
newpos = 0.0
for a, b in cuts:
    if a > pos:
        seg = piece(pos, a); mapping.append((pos, newpos, a)); pieces.append(seg); newpos += len(seg) / SR
    if (a, b) == SIG_CUT:
        ins = np.concatenate([np.zeros(int(jingle_gap * SR), np.float32), sig, np.zeros(int(after_gap * SR), np.float32)])
        pieces.append(ins); sig_start_new = newpos + jingle_gap; jingle_at = newpos; newpos += len(ins) / SR
    pos = b
if pos < len(voice) / SR: seg = piece(pos, len(voice) / SR); mapping.append((pos, newpos, len(voice) / SR)); pieces.append(seg); newpos += len(seg) / SR
# raccords : fondu enchaîné de 8 ms dans le silence
out = pieces[0]
for p in pieces[1:]:
    n = min(xf, len(out), len(p)); ramp = np.linspace(0, 1, n)
    out = np.concatenate([out[:-n], out[-n:] * (1 - ramp) + p[:n] * ramp, p[n:]])
write(os.path.join(R, "voiceover_ep2_v2.wav"), out)
total = len(out) / SR

# ---- 3) horodatages recalés
def f(t):
    for (o0, n0, o1) in mapping:
        if o0 - 1e-6 <= t <= o1 + 1e-6: return n0 + (t - o0)
    raise ValueError(t)
newW = []
for w in W:
    if w["start"] >= SIG_CUT[1] - 1e-6 or w["end"] <= SIG_CUT[0] + 1e-6:
        newW.append({**w, "start": round(f(w["start"]), 3), "end": round(f(w["end"]), 3), "seg": [0, 0]})
for w in ep1w:
    newW.append({**w, "start": round(sig_start_new + (w["start"] - sig0), 3), "end": round(sig_start_new + (w["end"] - sig0), 3), "seg": [0, 0]})
newW.sort(key=lambda w: w["start"])
# segments pour les sous-titres : un nouveau segment à chaque pause > 0.25 s
seg_id = 0
for i, w in enumerate(newW):
    if i and newW[i]["start"] - newW[i - 1]["end"] > 0.25: seg_id += 1
    w["seg"] = [seg_id, seg_id]
json.dump(newW, open(os.path.join(R, "sync", "words2.json"), "w"), ensure_ascii=False, indent=1)
json.dump({"duration": round(total, 3), "jingle_at": round(jingle_at, 3), "sig_start": round(sig_start_new, 3), "sig_end": round(sig_start_new + sig1 - sig0, 3),
           "orig_duration": round(len(voice) / SR, 3)}, open(os.path.join(R, "sync", "timing2.json"), "w"), indent=1)
# ---- contrôle : l'énergie de chaque mot est identique avant/après (aucun mot coupé)
bad = 0
for w in W:
    if w["end"] <= SIG_CUT[0] + 1e-6 or w["start"] >= SIG_CUT[1] - 1e-6:
        a0, a1 = w["start"], w["end"]; n0, n1 = f(a0), f(a1)
        if abs(np.log10(np.sqrt((voice[int(a0*SR):int(a1*SR)] ** 2).mean()) + 1e-9) - np.log10(np.sqrt((out[int(n0*SR):int(n1*SR)] ** 2).mean()) + 1e-9)) > 0.05: bad += 1
print(f"durée : {len(voice)/SR:.2f}s → {total:.2f}s (signature incluse) ; mots dont l'énergie diffère : {bad}/{len(W)}")
