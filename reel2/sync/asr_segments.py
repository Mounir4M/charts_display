#!/usr/bin/env python3
"""Transcrit chaque groupe de souffle séparément (Whisper via sherpa-onnx)."""
import sys, json, wave, numpy as np, sherpa_onnx as so
model_dir, prefix, wav, out = sys.argv[1:5]
SEG = [(0.39,7.07),(7.77,9.13),(9.53,13.22),(13.64,13.94),(14.62,17.31),(18.10,21.76),(22.14,27.05),(27.52,27.99),(28.36,30.62),(31.51,34.20),(34.56,36.93),(37.82,42.14),(42.66,45.95),(46.31,48.67),(49.12,51.69),(52.10,55.42)]
rec = so.OfflineRecognizer.from_whisper(encoder=f"{model_dir}/{prefix}-encoder.int8.onnx", decoder=f"{model_dir}/{prefix}-decoder.int8.onnx",
    tokens=f"{model_dir}/{prefix}-tokens.txt", language="ar", task="transcribe", num_threads=4)
with wave.open(wav) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
res = []
for a, b in SEG:
    s = rec.create_stream(); s.accept_waveform(sr, x[int(max(0, a - .15) * sr):int((b + .15) * sr)]); rec.decode_stream(s)
    res.append({"start": a, "end": b, "text": s.result.text.strip()}); print(f"{a:6.2f}-{b:6.2f} {s.result.text.strip()}", flush=True)
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
