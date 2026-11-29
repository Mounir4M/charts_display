#!/usr/bin/env python3
"""Contrôle de synchro lèvres/voix sur la vidéo montée : mouvement de la zone de la bouche (différence d'images) vs enveloppe de la voix, corrélation glissante."""
import os, json, wave, numpy as np
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
face = json.load(open(os.path.join(Wk, "face.json")))["boxes"]; N = len(os.listdir(os.path.join(Wk, "frames_in")))
mot = np.zeros(N); prev = None
for i in range(N):
    x, y, w, h = face[min(i // 3, len(face) - 1)]
    im = Image.open(os.path.join(Wk, "frames_in", f"f{i+1:05d}.jpg")).convert("L").crop((int(x + .2 * w), int(y + .62 * h), int(x + .8 * w), int(y + .98 * h))).resize((48, 24))
    a = np.asarray(im, np.float32)
    if prev is not None: mot[i] = np.abs(a - prev).mean()
    prev = a
with wave.open(os.path.join(Wk, "voice_final.wav")) as w: sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
hop = sr // 30; env = np.array([np.sqrt((v[i * hop:(i + 1) * hop] ** 2).mean() + 1e-12) for i in range(N)])
def z(a): return (a - a.mean()) / (a.std() + 1e-9)
mot_s = np.convolve(mot, np.ones(3) / 3, "same"); env_s = np.convolve(env, np.ones(3) / 3, "same")
res = []
for st in range(0, N - 300, 150):
    a = z(env_s[st:st + 300]); b = z(mot_s[st:st + 300]); best = (-1, 0)
    for lag in range(-8, 9):
        if lag >= 0: c = np.mean(a[lag:] * b[:len(b) - lag]) if lag else np.mean(a * b)
        else: c = np.mean(a[:lag] * b[-lag:])
        if c > best[0]: best = (c, lag)
    res.append((st / 30, best[1], best[0]))
lags = np.array([r[1] for r in res]); cs = np.array([r[2] for r in res])
for t, l, c in res: print(f"  fenêtre {t:6.1f}–{t+10:6.1f} s : décalage {l*33.3:+5.0f} ms (corrélation {c:.2f})")
good = cs > 0.15
print(f"fenêtres exploitables (corr > 0,15) : {good.sum()}/{len(res)} ; décalage médian {np.median(lags[good])*33.3:+.0f} ms ; écart max {np.abs(lags[good]).max()*33.3:.0f} ms (1 image = 33 ms)")
