#!/usr/bin/env python3
"""Prépare les sujets détourés : harmonisation de la couleur camel entre les images, recadrage sur le sujet,
métadonnées (pieds, axe) pour que build2.py les pose à la même échelle et sur la même ligne de sol.
Sorties : stage/<nom>.png (RGBA recadré) + stage/meta.json"""
import os, json, numpy as np
from PIL import Image, ImageFilter
R = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(R, "stage"), exist_ok=True)
NAMES = ["01_hero", "02a_taille_dehors", "02b_taille_rentree", "03a_longueur_trop_long", "03b_longueur_ajuste", "03c_ourlet_detail",
         "04a_couleur_ivoire", "05_final_mouvement", "06_jean"]

def rgb2lab(rgb):
    a = rgb / 255.0; a = np.where(a > .04045, ((a + .055) / 1.055) ** 2.4, a / 12.92)
    M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
    xyz = a @ M.T / np.array([.95047, 1, 1.08883]); f = np.where(xyz > .008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def lab2rgb(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1); xyz = np.where(f ** 3 > .008856, f ** 3, (f - 16 / 116) / 7.787) * np.array([.95047, 1, 1.08883])
    M = np.linalg.inv(np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]))
    lin = xyz @ M.T; a = np.where(lin > .0031308, 1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - .055, 12.92 * lin)
    return np.clip(a * 255, 0, 255)

def camel_mask(arr, alpha, y0, y1):
    """Pixels du pantalon camel : zone verticale [y0,y1], teinte orangée saturée, alpha plein, hors peau (peau = plus claire / moins saturée)."""
    rgb = arr.astype(np.float32) / 255; mx = rgb.max(-1); mn = rgb.min(-1); d = mx - mn + 1e-6
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = d / (mx + 1e-6)
    m = (alpha > 240) & (h > 23) & (h < 42) & (s > .5) & (mx > .35) & (mx < .85)
    yy = np.arange(arr.shape[0])[:, None]; m &= (yy >= y0) & (yy <= y1)
    return m

meta = {}; ref = None; imgs = {}
for n in NAMES:
    im = Image.open(os.path.join(R, "cutouts", n + ".png")).convert("RGBA"); imgs[n] = np.asarray(im).copy()
# référence couleur : pantalon de 01_hero (zone du pantalon, au-dessus des bottines)
def pants_zone(n, a):
    ys, xs = np.where(a[..., 3] > 200); bottom = ys.max()
    if n == "03c_ourlet_detail": return 0, int(bottom)
    return int(bottom * .30), int(bottom)
hero = imgs["01_hero"]; y0, y1 = pants_zone("01_hero", hero)
mh = camel_mask(hero[..., :3], hero[..., 3], y0, y1); lab_ref = rgb2lab(hero[..., :3][mh].astype(np.float32))
mu_ref, sd_ref = lab_ref.mean(0), lab_ref.std(0) + 1e-6
print("référence camel (Lab) :", np.round(mu_ref, 1), "pixels:", int(mh.sum()))
for n in NAMES:
    a = imgs[n].copy(); y0, y1 = pants_zone(n, a)
    m = camel_mask(a[..., :3], a[..., 3], y0, y1)
    if n not in ("06_jean",) and m.sum() > 2000:
        lab = rgb2lab(a[..., :3][m].astype(np.float32)); mu, sd = lab.mean(0), lab.std(0) + 1e-6
        # transfert de moyenne/écart-type sur le pantalon (fort) ; le flou de masque évite les halos
        from PIL import ImageFilter
        soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
        full = rgb2lab(a[..., :3].astype(np.float32))
        tgt = (full - mu) * (sd_ref / sd) * 0.7 + (full - mu) * 0.3 + mu_ref
        if n == "03c_ourlet_detail":
            # gros plan : reflets plus saturés qu'en pied → compression de la chroma au-delà de 37,5 et léger décalage de teinte vers le beige
            ch = np.hypot(tgt[..., 1], tgt[..., 2]); hue = np.arctan2(tgt[..., 2], tgt[..., 1]) - np.radians(2.5)
            ch2 = np.where(ch > 37.5, 37.5 + (ch - 37.5) * 0.2, ch) * 0.965
            tgt = np.stack([tgt[..., 0], ch2 * np.cos(hue), ch2 * np.sin(hue)], -1)
        out = lab2rgb(tgt); a[..., :3] = (a[..., :3] * (1 - soft[..., None] * .95) + out * (soft[..., None] * .95)).astype(np.uint8)
        print(f"{n}: camel Lab {np.round(mu,1)} → {np.round(mu_ref,1)} ({int(m.sum())} px)")
    if n == "03c_ourlet_detail":
        # liseré orange vif sur le bord (hors masque camel) : on écrête toute chroma excessive de l'ensemble du sujet
        lab = rgb2lab(a[..., :3].astype(np.float32)); ch = np.hypot(lab[..., 1], lab[..., 2]); hue = np.arctan2(lab[..., 2], lab[..., 1])
        hot = (ch > 41) & (lab[..., 1] > 8)
        ch2 = np.where(hot, 38.0 + (ch - 41) * 0.12, ch); hue2 = np.where(hot, np.radians(57.5) * .6 + hue * .4, hue)
        new = lab2rgb(np.stack([lab[..., 0], ch2 * np.cos(hue2), ch2 * np.sin(hue2)], -1))
        soft = np.asarray(Image.fromarray((hot * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255
        a[..., :3] = (a[..., :3] * (1 - soft[..., None]) + new * soft[..., None]).astype(np.uint8)
    if n == "03c_ourlet_detail":
        # réglage « à l'œil » du pantalon seul (bottines intactes) : un peu moins orangé (teinte +2,5°) et hautes lumières abaissées pour coller aux plans en pied
        YH = 1177                                            # bas du pantalon dans ce recadrage (largeur opaque < 500 px en dessous)
        lab = rgb2lab(a[..., :3].astype(np.float32)); L = lab[..., 0]; ch = np.hypot(lab[..., 1], lab[..., 2]); hue = np.arctan2(lab[..., 2], lab[..., 1])
        zone = np.zeros(a.shape[:2], np.float32); zone[:YH, :] = 1; zone *= (a[..., 3] > 200)
        zone = np.asarray(Image.fromarray((zone * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
        Lm = L[(a[..., 3] > 200) & (np.arange(a.shape[0])[:, None] < YH)].mean()
        L2 = Lm + (L - Lm) * 0.8 - 0.5; ch2 = ch * 0.98; hue2 = hue + np.radians(2.5)
        new = lab2rgb(np.stack([L2, ch2 * np.cos(hue2), ch2 * np.sin(hue2)], -1))
        a[..., :3] = (a[..., :3] * (1 - zone[..., None]) + new * zone[..., None]).astype(np.uint8)
    ys, xs = np.where(a[..., 3] > 20); y_top, y_bot, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    crop = Image.fromarray(a).crop((x0, y_top, x1 + 1, y_bot + 1)); crop.save(os.path.join(R, "stage", n + ".png"))
    # axe vertical : centre de masse du buste (tiers supérieur de la silhouette)
    top = a[y_top:y_top + (y_bot - y_top) // 3, :, 3] > 128; cx = float(np.nonzero(top)[1].mean()) - x0 if top.any() else (x1 - x0) / 2
    meta[n] = {"w": int(x1 - x0 + 1), "h": int(y_bot - y_top + 1), "cx": round(cx, 1), "src_top": int(y_top), "src_bottom": int(y_bot), "src_x0": int(x0)}
json.dump(meta, open(os.path.join(R, "stage", "meta.json"), "w"), indent=1)
print({k: (v["w"], v["h"], v["cx"]) for k, v in meta.items()})
