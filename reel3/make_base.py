#!/usr/bin/env python3
"""Vidéo de base + voix du Reel 03, à partir de work/edl.json (segments en temps SOURCE de l'audio).
- image : retournement horizontal, 1080×1920, recadrages alternés 1,00 / 1,08, étalonnage chaud ; l'image est avancée de AV_OFFSET s
  par rapport au son (les lèvres précèdent la voix de ≈ 0,12 s sur l'enregistrement d'origine, micro-cravate) ;
- durées exactes en images (n/30 s) pour que le son et l'image restent alignés après recollage ;
- voix : débruitée (RNNoise), découpée aux mêmes bornes, fondus 15 ms, puis masterisée à −14 LUFS (2 passes).
Sorties : work/base.mp4, work/voice_final.wav, work/edl.json mis à jour (frames, dur, t_out, vsrc_in)."""
import json, os, subprocess, wave, re, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work"); os.makedirs(os.path.join(Wk, "seg"), exist_ok=True)
AV_OFFSET = 0.12
D = json.load(open(os.path.join(Wk, "edl.json"))); E = D["edl"]; t = 0.0; lst = []
for i, s in enumerate(E):
    n = max(1, int(round(s["dur"] * 30))); s["frames"] = n; s["dur"] = round(n / 30, 4); s["t_out"] = round(t, 4); t += n / 30
    s["vsrc_in"] = round(max(0.0, s["src_in"] - AV_OFFSET), 3)
    z = s.get('z', 1.0 if i % 2 == 0 else 1.08)
    zoom = "" if z == 1.0 else f",scale={int(1080*z)}:{int(1920*z)},crop=1080:1920:{int((1080*z-1080)*0.5)}:{int((1920*z-1920)*0.30)}"
    vf = (f"hflip,scale=1080:1920:flags=lanczos{zoom},fps=30,eq=contrast=1.04:saturation=1.10:gamma=0.98,"
          "colorbalance=rs=0.03:bs=-0.03:rm=0.02:bm=-0.02,format=yuv420p")
    out = os.path.join(Wk, "seg", f"s{i:02d}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{s['vsrc_in']}", "-i", os.path.join(Wk, "full_src.mp4"), "-vf", vf, "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-r", "30", out], check=True)
    lst.append(f"file '{out}'")
D["duration"] = round(t, 3); D["av_offset"] = AV_OFFSET; json.dump(D, open(os.path.join(Wk, "edl.json"), "w"), ensure_ascii=False, indent=1)
open(os.path.join(Wk, "seg", "list.txt"), "w").write("\n".join(lst))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(Wk, "seg", "list.txt"), "-c", "copy", os.path.join(Wk, "base.mp4")], check=True)
# voix recollée (image-exacte) puis masterisée
with wave.open(os.path.join(Wk, "clean.wav")) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
parts = []
for s in E:
    a = int(round(s["src_in"] * sr)); seg = x[a:a + int(round(s["dur"] * sr))].copy(); k = int(0.015 * sr); seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k); parts.append(seg)
y = np.concatenate(parts)
with wave.open(os.path.join(Wk, "voice_edit.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
SPEED = float(os.environ.get("SPEED", "1.0"))
PRE = (f"atempo={SPEED}," if SPEED != 1.0 else "") + "highpass=f=75,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(Wk, "voice_edit.wav"), "-af", f"{PRE},loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S).group(0))
af = (f"{PRE},loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(Wk, "voice_edit.wav"), "-af", af, "-ar", "48000", os.path.join(Wk, "voice_final.wav")], check=True)
print(f"base ok : {sum(s['frames'] for s in E)} images = {t:.2f} s ; voix {len(y)/sr:.2f} s")
