#!/usr/bin/env python3
"""Essai 2 : parole seule (silences retirés) en blocs ≤ 26 s → Whisper large-v3. Sortie : work/large_dense.json"""
import sys, json, os, numpy as np, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vad import load
import sherpa_onnx as so
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
MODELS = "/tmp/claude-0/-home-user-charts-display/29b04220-f704-5971-b0c5-87dcdde2b909/scratchpad/models"
x, sr = load(os.path.join(Wk, "clean_16k.wav")); G = json.load(open(os.path.join(Wk, "groups.json")))
chunks = []; cur = []; dur = 0
for i, (a, b) in enumerate(G):
    if cur and dur + (b - a) + .25 > 26: chunks.append(cur); cur = []; dur = 0
    cur.append(i); dur += (b - a) + .25
chunks.append(cur)
d = f"{MODELS}/sherpa-onnx-whisper-large-v3"
rec = so.OfflineRecognizer.from_whisper(encoder=f"{d}/large-v3-encoder.int8.onnx", decoder=f"{d}/large-v3-decoder.int8.onnx", tokens=f"{d}/large-v3-tokens.txt", language="ar", task="transcribe", num_threads=4)
out = []
for k, idxs in enumerate(chunks):
    parts = []
    for i in idxs:
        a, b = G[i]; parts.append(x[int(max(0, a - .1) * sr):int((b + .1) * sr)]); parts.append(np.zeros(int(.25 * sr), np.float32))
    sig = np.concatenate(parts); s = rec.create_stream(); s.accept_waveform(sr, sig); rec.decode_stream(s)
    out.append({"chunk": k, "groups": idxs, "dur": round(len(sig) / sr, 1), "text": s.result.text.strip()}); print(f"{k+1}/{len(chunks)} ({len(sig)/sr:.0f}s, groupes {idxs[0]}–{idxs[-1]}): {s.result.text.strip()}", flush=True)
    json.dump(out, open(os.path.join(Wk, "large_dense.json"), "w"), ensure_ascii=False, indent=1)
