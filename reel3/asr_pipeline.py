#!/usr/bin/env python3
"""Transcription en deux passes : groupes de souffle (VAD) → Whisper small par groupe ; blocs ≤ 27 s → Whisper large-v3.
Sorties : work/groups.json, work/small.json, work/large.json"""
import sys, json, wave, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vad import load, envelope, intervals
import sherpa_onnx as so
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
MODELS = "/tmp/claude-0/-home-user-charts-display/29b04220-f704-5971-b0c5-87dcdde2b909/scratchpad/models"
x, sr = load(os.path.join(Wk, "clean_16k.wav")); db, hop = envelope(x, sr)
peak = np.percentile(db, 95)
groups = [list(g) for g in intervals(db, hop, peak - 26, 0.22, 0.12)]
json.dump(groups, open(os.path.join(Wk, "groups.json"), "w"))
print(len(groups), "groupes de souffle ; durée parole %.1f s" % sum(b - a for a, b in groups), flush=True)
def recog(name, prefix):
    d = f"{MODELS}/sherpa-onnx-whisper-{name}"
    return so.OfflineRecognizer.from_whisper(encoder=f"{d}/{prefix}-encoder.int8.onnx", decoder=f"{d}/{prefix}-decoder.int8.onnx", tokens=f"{d}/{prefix}-tokens.txt", language="ar", task="transcribe", num_threads=4)
def run(rec, a, b):
    s = rec.create_stream(); s.accept_waveform(sr, x[int(max(0, a - .12) * sr):int((b + .12) * sr)]); rec.decode_stream(s); return s.result.text.strip()
if sys.argv[1] == "small":
    rec = recog("small", "small"); out = []
    for i, (a, b) in enumerate(groups):
        t = run(rec, a, b); out.append({"i": i, "start": a, "end": b, "text": t})
        if i % 10 == 0: print("small", i, "/", len(groups), flush=True)
    json.dump(out, open(os.path.join(Wk, "small.json"), "w"), ensure_ascii=False, indent=1)
else:
    # blocs ≤ 27 s aux frontières de groupes
    chunks = []; cur = None
    for i, (a, b) in enumerate(groups):
        if cur is None: cur = [i, i, a, b]
        elif b - cur[2] <= 27: cur[1] = i; cur[3] = b
        else: chunks.append(cur); cur = [i, i, a, b]
    chunks.append(cur); print(len(chunks), "blocs", [(round(c[2], 1), round(c[3], 1)) for c in chunks], flush=True)
    rec = recog("large-v3", "large-v3"); out = []
    for k, (g0, g1, a, b) in enumerate(chunks):
        t = run(rec, a, b); out.append({"chunk": k, "g0": g0, "g1": g1, "start": a, "end": b, "text": t}); print(f"large {k+1}/{len(chunks)}: {t[:80]}", flush=True)
        json.dump(out, open(os.path.join(Wk, "large.json"), "w"), ensure_ascii=False, indent=1)
