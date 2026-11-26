#!/usr/bin/env python3
"""Détourage des images de l'épisode 2 (BiRefNet via rembg) → cutouts/*.png (RGBA)."""
import os, sys, time
from PIL import Image
from rembg import new_session, remove
R = os.path.dirname(os.path.abspath(__file__))
names = ["01_hero", "02a_taille_dehors", "02b_taille_rentree", "03a_longueur_trop_long", "03b_longueur_ajuste", "03c_ourlet_detail",
         "04a_couleur_ivoire", "05_final_mouvement", "06_jean"]
s = new_session("birefnet-general")
for n in (sys.argv[1:] or names):
    t0 = time.time(); im = Image.open(os.path.join(R, "photos", n + ".png")).convert("RGB")
    out = remove(im, session=s, post_process_mask=True)
    out.save(os.path.join(R, "cutouts", n + ".png")); print(f"{n}: {time.time()-t0:.0f}s", flush=True)
