import sys, wave, numpy as np, sherpa_onnx as so
md, pre, wav, a, b = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
rec = so.OfflineRecognizer.from_whisper(encoder=f"{md}/{pre}-encoder.int8.onnx", decoder=f"{md}/{pre}-decoder.int8.onnx", tokens=f"{md}/{pre}-tokens.txt", language="ar", task="transcribe", num_threads=4)
with wave.open(wav) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
s = rec.create_stream(); s.accept_waveform(sr, x[int(a * sr):int(b * sr)]); rec.decode_stream(s); print(f"[{a}-{b}]", s.result.text)
