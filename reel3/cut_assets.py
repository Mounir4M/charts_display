#!/usr/bin/env python3
"""Détourage (BiRefNet) des éléments des 6 images → assets/cut/<nom>.png (RGBA recadré). Un appel = un élément."""
import sys, os, json
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__))
SPEC = {  # nom : (image source, boîte)
 "look_cluster": ("look", (15, 280, 690, 1115)), "bag": ("look", (420, 672, 678, 915)), "watch": ("look", (572, 432, 642, 562)),
 "earrings": ("look", (540, 305, 648, 402)), "sunglasses": ("look", (538, 595, 688, 658)), "scarf": ("look", (18, 598, 158, 950)),
 "shoes": ("look", (378, 912, 638, 1108)), "trousers": ("look", (105, 500, 380, 1112)), "blouse": ("look", (80, 285, 392, 522)), "blazer": ("look", (325, 285, 582, 752)),
 "cover_cluster": ("cover", (0, 120, 545, 1260)), "woman_left": ("pairs", (150, 362, 445, 1230)), "woman_hijab": ("pairs", (570, 362, 880, 1205)),
 "icon_A": ("morpho", (105, 432, 172, 545)), "icon_V": ("morpho", (300, 432, 362, 545)), "icon_H": ("morpho", (485, 432, 545, 545)), "icon_X": ("morpho", (670, 432, 740, 545)), "icon_O": ("morpho", (862, 432, 920, 545)),
 "w_X": ("morpho", (615, 640, 785, 1040)),
 "pair1": ("colors", (373, 524, 474, 588)), "pair2": ("colors", (373, 640, 474, 704)), "pair3": ("colors", (373, 760, 474, 824)), "pair4": ("colors", (373, 880, 474, 944)),
}
if __name__ == "__main__":
    from rembg import new_session, remove
    s = new_session("birefnet-general")
    for n in sys.argv[1:]:
        src, box = SPEC[n]; im = Image.open(os.path.join(R, "assets", "src", src + ".png")).convert("RGB").crop(box)
        k = max(1, 700 // max(im.size)); big = im.resize((im.width * k, im.height * k), Image.LANCZOS) if k > 1 else im
        out = remove(big, session=s, post_process_mask=True)
        if k > 1: out = out.resize(im.size, Image.LANCZOS)
        bb = out.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if bb: out = out.crop(bb)
        out.save(os.path.join(R, "assets", "cut", n + ".png")); print(n, out.size, flush=True)
