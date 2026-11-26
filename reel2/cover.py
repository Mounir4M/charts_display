#!/usr/bin/env python3
"""Couverture de l'épisode 2 (1080×1920, avec zone centrale 4:5 sûre pour la grille Instagram) → out/cover_ep2.png"""
import os, sys
R2 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R2)
import build2 as X
from PIL import Image, ImageDraw
B = X.B
im = X.stage_bg(ground=1520)
X.place(im, "01_hero", 540, 1520, .74, shad=True)
# dégradé ivoire en haut pour la lisibilité du titre
B.gradient(im, 0, 470, B.IVORY, .92, 0.0)
d = ImageDraw.Draw(im)
def center(text, y, font, fill, arabic=True):
    layer = B.text_layer(text, font[0], font[1], fill)
    B.paste_c(im, layer, 540, y)
center("قصيرة فالقامة؟", 190, (B.AMIRI, 138), B.CHOC)
center("3 تفاصيل تشوفيهم فالسروال", 325, (B.AMIRI, 74), B.BORD)
center("White Friday sans regret — avec IN&OUT", 1640, (B.PLAY, 42), B.BORD)
B.paste_c(im, B.logo_img(400), 540, 1775)
im.save(os.path.join(R2, "out", "cover_ep2.png"))
# recadrage 4:5 pour la grille du profil
im.crop((0, 150, 1080, 150 + 1350)).save(os.path.join(R2, "out", "cover_ep2_4x5.png"))
print("couverture :", im.size)
