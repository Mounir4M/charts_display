#!/usr/bin/env python3
"""Couvertures de l'épisode 2, composées séparément pour chaque format (aucun recadrage d'un format vers l'autre) :
 - out/cover_ep2.png      1080×1920 (9:16) — titres sous les 14 % du haut ;
 - out/cover_ep2_4x5.png  1080×1350 (4:5)  — marges ≥ 70 px autour du titre, du sujet (bottines comprises), de la signature et du logo."""
import os, sys
R2 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R2)
import build2 as X
import numpy as np
from PIL import Image, ImageDraw
import art
B = X.B
SIG = "White Friday sans regret — avec IN&OUT"

def put(im, text, cx, cy, font, size, color, var="Bold"):
    B.paste_c(im, B.text_layer(text, font, size, color, var), cx, cy)

def floor(im, ground, w, h):
    d = ImageDraw.Draw(im); d.rectangle((0, ground - 4, w, h), fill=(238, 226, 211)); d.line((0, ground - 4, w, ground - 4), fill=(222, 205, 185), width=3)

def cover_9x16():
    W, H = 1080, 1920; ground = 1460
    im = B.bg_ivory(); B.paste(im, art.arch(700, ground - 330, B.SANDD), 190, 330, .85); floor(im, ground, W, H)
    X.place(im, "01_hero", 540, ground, .60)
    B.gradient(im, 0, 560, B.IVORY, .92, 0.0)
    put(im, "قصيرة فالقامة؟", 540, 360, B.AMIRI, 120, B.CHOC)
    put(im, "3 تفاصيل تشوفيهم فالسروال", 540, 478, B.AMIRI, 66, B.BORD)
    put(im, SIG, 540, 1575, B.PLAY, 40, B.BORD, "SemiBold")
    B.paste_c(im, B.logo_img(340), 540, 1705)
    im.save(os.path.join(R2, "out", "cover_ep2.png")); return im

def cover_4x5():
    W, H = 1080, 1350; ground = 1015
    im = B.bg_ivory().crop((0, 0, W, H)); B.paste(im, art.arch(430, ground - 135, B.SANDD), 120, 135, .85); floor(im, ground, W, H)
    X.place(im, "01_hero", 335, ground, .62)
    # bloc de texte à droite (lecture de droite à gauche), marge 70 px
    cx = 790
    put(im, "قصيرة", cx, 300, B.AMIRI, 124, B.CHOC); put(im, "فالقامة؟", cx, 440, B.AMIRI, 124, B.CHOC)
    ImageDraw.Draw(im).line((cx - 60, 540, cx + 60, 540), fill=B.OCRE, width=5)
    for k, t in enumerate(["3 تفاصيل", "تشوفيهم", "فالسروال"]): put(im, t, cx, 625 + k * 88, B.AMIRI, 62, B.BORD)
    put(im, SIG, 540, 1072, B.PLAY, 36, B.BORD, "SemiBold")
    B.paste_c(im, B.logo_img(290), 540, 1190)
    im.save(os.path.join(R2, "out", "cover_ep2_4x5.png")); return im

def margins(im, bg_ref, name):
    """Marge minimale entre le contenu (pixels différents du fond de référence) et les bords."""
    a = np.asarray(im.convert("RGB")).astype(int); b = np.asarray(bg_ref.convert("RGB")).astype(int)
    diff = (np.abs(a - b).sum(-1) > 60); ys, xs = np.where(diff)
    print(f"{name}: contenu x {xs.min()}–{xs.max()} / {im.width} · y {ys.min()}–{ys.max()} / {im.height} → marges haut {ys.min()} bas {im.height-1-ys.max()} gauche {xs.min()} droite {im.width-1-xs.max()}")

if __name__ == "__main__":
    a = cover_9x16(); b = cover_4x5()
    # marges : on compare à la même scène sans texte, sujet ni logo
    ref = B.bg_ivory();
    ys = a.height; print("9:16 :", a.size, "| 4:5 :", b.size)
