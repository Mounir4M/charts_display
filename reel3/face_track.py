#!/usr/bin/env python3
"""Suivi du visage sur la vidéo de base (cadre 1080×1920) : détection Haar toutes les 3 images, interpolation et lissage. Sortie : work/face.json"""
import subprocess, json, os, numpy as np, cv2
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
W, H = 540, 960
cmd = ["ffmpeg", "-v", "error", "-i", os.path.join(Wk, "base.mp4"), "-vf", f"fps=10,scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE); casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
boxes = []; n = 0
while True:
    buf = p.stdout.read(W * H)
    if len(buf) < W * H: break
    g = np.frombuffer(buf, np.uint8).reshape(H, W); g = cv2.equalizeHist(g)
    f = casc.detectMultiScale(g, 1.1, 5, minSize=(90, 90), maxSize=(420, 420))
    if len(f): x, y, w, h = max(f, key=lambda r: r[2] * r[3]); boxes.append([x * 2, y * 2, w * 2, h * 2])
    else: boxes.append(None)
    n += 1
det = [b for b in boxes if b is not None]; print(n, "images analysées ; visage détecté sur", len(det), "(%.0f %%)" % (100 * len(det) / n))
ref = np.median(np.array(det), 0) if det else np.array([330, 520, 330, 330])
fill = []; last = ref
for b in boxes:
    last = np.array(b) if b is not None else last; fill.append(last.copy())
fill = np.array(fill, float); k = np.ones(5) / 5
sm = np.stack([np.convolve(np.pad(fill[:, i], 2, mode="edge"), k, "valid") for i in range(4)], 1)
json.dump({"fps": 10, "boxes": sm.round(1).tolist(), "median": [round(float(v), 1) for v in ref]}, open(os.path.join(Wk, "face.json"), "w"))
print("visage médian (x,y,l,h) en 1080×1920 :", [round(float(v)) for v in ref])
