#!/usr/bin/env python3
"""Vidéo de base du Reel 03 : retournement horizontal (enseigne à l'endroit), cadrage vertical 1080×1920, coupes de la liste de montage
avec recadrages alternés (1,00 / 1,08), étalonnage chaud léger. Voix débruitée recollée avec fondus de 15 ms.
Sorties : work/base.mp4 (sans son), work/voice_edit.wav"""
import json, os, subprocess, wave, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work"); os.makedirs(os.path.join(Wk, "seg"), exist_ok=True)
E = json.load(open(os.path.join(Wk, "edl.json")))["edl"]
lst = []
for i, s in enumerate(E):
    a, b = s["src_in"], s["src_out"]; z = 1.0 if i % 2 == 0 else 1.08
    zoom = "" if z == 1.0 else f",scale={int(1080*z)}:{int(1920*z)},crop=1080:1920:{int((1080*z-1080)*0.5)}:{int((1920*z-1920)*0.30)}"
    vf = (f"hflip,scale=1080:1920:flags=lanczos{zoom},fps=30,eq=contrast=1.04:saturation=1.10:gamma=0.98,"
          "colorbalance=rs=0.03:bs=-0.03:rm=0.02:bm=-0.02,format=yuv420p")
    out = os.path.join(Wk, "seg", f"s{i:02d}.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a}", "-t", f"{b-a:.3f}", "-i", os.path.join(Wk, "full_src.mp4"), "-vf", vf, "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-r", "30", out], check=True)
    lst.append(f"file '{out}'")
open(os.path.join(Wk, "seg", "list.txt"), "w").write("\n".join(lst))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(Wk, "seg", "list.txt"), "-c", "copy", os.path.join(Wk, "base.mp4")], check=True)
# voix : découpe numpy + fondus
with wave.open(os.path.join(Wk, "clean.wav")) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
parts = []
for s in E:
    seg = x[int(round(s["src_in"] * sr)):int(round(s["src_out"] * sr))].copy(); n = int(0.015 * sr)
    seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n); parts.append(seg)
y = np.concatenate(parts)
with wave.open(os.path.join(Wk, "voice_edit.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
print("ok ; voix", round(len(y) / sr, 2), "s")
