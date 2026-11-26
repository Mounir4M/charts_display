#!/usr/bin/env python3
"""Reel 02 — « قصيرة فالقامة؟ 3 تفاصيل قبل ما تشري السروال ».
Réutilise le moteur de l'épisode 1 (charte, typographie, transitions, sous-titres karaoké, sons) avec les images détourées de l'épisode 2.
Usage : python3 build2.py [numéros d'images]   → out/frames/*.jpg  (puis python3 finalize2.py pour le mixage et l'export 1,1×)"""
import os, sys, json, math
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter
R2 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(R2, "..", "reel"))
import build as B
import art

# ---- données de l'épisode 2 (voix recalée) -------------------------------------------------------------------------------
B.WORDS = json.load(open(os.path.join(R2, "sync", "words2.json")))
B.CHUNKS = B.make_chunks()
TIM = json.load(open(os.path.join(R2, "sync", "timing2.json")))
META = json.load(open(os.path.join(R2, "stage", "meta.json")))
DUR2 = TIM["duration"] + 0.35
W, H, FPS = B.W, B.H, B.FPS
T, E = B.T, B.E
pr, back, ease, easeio, lerp, clamp = B.pr, B.back, B.ease, B.easeio, B.lerp, B.clamp
IVORY, CHOC, BORD, SAND, SANDD, OCRE, CARAMEL = B.IVORY, B.CHOC, B.BORD, B.SAND, B.SANDD, B.OCRE, B.CARAMEL
AMIRI, PLAY, CAIRO = B.AMIRI, B.PLAY, B.CAIRO

GROUND, S0 = 1310, 0.60          # ligne de sol commune et échelle commune des sujets (zones de sécurité Reels : titres sous 14 % du haut)
SAFE_TOP = 270                   # 14 % de 1920
SUB_Y = 1330                     # sous-titres remontés (centre ≈ 1425)

# ---- images -------------------------------------------------------------------------------------------------------------
def sprite(name): return B.cached(("sp", name), lambda: Image.open(os.path.join(R2, "stage", name + ".png")).convert("RGBA"))
def photo2(name): return B.cached(("ph2", name), lambda: Image.open(os.path.join(R2, "photos", name + ".png")).convert("RGB"))
def ref_img(name): return B.cached(("ref", name), lambda: Image.open(os.path.join(R2, "refs", name + ".jpg")).convert("RGB"))

def shadow(w, a=.30):
    def mk():
        sh = Image.new("RGBA", (int(w * 1.4), 120), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        d.ellipse((int(w * .2), 40, int(w * 1.2), 82), fill=(70, 42, 26, int(255 * a)))
        return sh.filter(ImageFilter.GaussianBlur(14))
    return B.cached(("shd2", int(w)), mk)

def place(im, name, cx, ground=GROUND, s=S0, al=1.0, shad=True, dx=0):
    sp = sprite(name); m = META[name]
    w, h = int(sp.width * s), int(sp.height * s)
    key = ("sc", name, w)
    img = B.cached(key, lambda: sp.resize((max(2, w), max(2, h)), Image.LANCZOS))
    x, y = cx - m["cx"] * s + dx, ground - h
    if shad and al > .02:
        sh = shadow(w * .8, .30 * clamp(al)); im.paste(sh, (int(cx + dx - sh.width / 2), int(ground - 62)), sh)
    B.paste(im, img, x, y, al)

# ---- décor de scène (charte) ------------------------------------------------------------------------------------------
def stage_bg(arch=True, ground=GROUND):
    def mk():
        im = B.bg_ivory(); d = ImageDraw.Draw(im)
        if arch: B.paste(im, art.arch(700, ground - 300, SANDD), 190, 300, .85)
        d.rectangle((0, ground - 4, W, H), fill=(238, 226, 211))
        g = Image.new("L", (1, H - ground));
        for y in range(H - ground): g.putpixel((0, y), int(30 * (1 - y / (H - ground))))
        im.paste(Image.new("RGB", (W, H - ground), (205, 180, 150)), (0, ground), g.resize((W, H - ground)))
        d.line((0, ground - 4, W, ground - 4), fill=(222, 205, 185), width=3)
        return im
    return B.cached(("stagebg", arch, ground), mk).copy()

def badge(im, n, cx, cy, t, t0, size=88):
    p = pr(t, t0, .5, back)
    if p <= 0.02: return
    r = int(size / 2 * p); d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=OCRE)
    if p > .5: d.text((cx, cy - 2), str(n), font=B.font(PLAY, int(size * .62 * p)), fill=CHOC, anchor="mm")

def heart(im, cx, cy, s, color):
    pts = []
    for i in range(0, 360, 4):
        a = math.radians(i); x = 16 * math.sin(a) ** 3; y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s, cy - y * s))
    ImageDraw.Draw(im).polygon(pts, fill=color)

# ---- scènes --------------------------------------------------------------------------------------------------------------
T_SIG = T("White") - .35
T_TIP1 = T("أول") - .30
T_TIP2 = T("ثاني") - .30
T_TIP3 = T("ثالث") - .30
T_FREE = T("وهاد") - .30
T_CTA = T("بغيتي", T("المهم")) - .30

def s_hook(t):
    im = stage_bg()
    pa = pr(t, 0.0, .7); sc = .55 * (1 + .012 * clamp(t / 6))
    hero_al = 1 - pr(t, T("تشوفيهم") - .1, .4)
    place(im, "01_hero", 540, GROUND, sc, clamp(pa) * hero_al)
    B.put_text(im, "قصيرة فالقامة؟", 540, 352, AMIRI, 100, CHOC, t, T("قصيرة") - .05, .8, "wipe_r")
    B.put_text(im, "3 تفاصيل قبل ما تشري السروال", 540, 450, AMIRI, 54, BORD, t, T("ثلاثة") - .05, .8, "wipe_r")
    cards = [("02b_taille_rentree", T("تشوفيهم")), ("03b_longueur_ajuste", T("قبل")), ("04a_couleur_ivoire", T("تشري"))]
    for i, (n, ts) in enumerate(cards):
        p = pr(t, ts - .05, .6, back)
        if p <= 0.02: continue
        img = B.cached(("hc", n), lambda n=n: B.window(photo2(n), 300, 540))
        B.card(im, img, 190 + i * 350, 850 + (1 - clamp(p)) * 120, clamp(p * 1.4), 1.0, 26)
        if p > .8: ImageDraw.Draw(im).text((190 + i * 350, 1190), str(i + 1), font=B.font(PLAY, 80), fill=OCRE, anchor="mm")
    return im

def s_sig(t):
    im = B.bg_bord(); d = ImageDraw.Draw(im)
    d.ellipse((-300, 1100, 700, 2100), fill=(143, 88, 44)); d.ellipse((500, -300, 1300, 500), fill=(143, 88, 44))
    B.put_text(im, "White Friday", 540, 700, PLAY, 138, IVORY, t, T("White") - .05, .8, "wipe_l")
    B.put_text(im, "sans regret", 540, 860, PLAY, 138, IVORY, t, T("sans") - .05, .8, "wipe_l")
    p = pr(t, T("regret"), .7)
    d.line((540 - 150 * p, 960, 540 + 150 * p, 960), fill=OCRE, width=5)
    B.put_text(im, "avec IN&OUT", 540, 1060, PLAY, 90, SAND, t, T("avec") - .05, .7, "rise")
    return im

def title(im, n, text, t, t0):
    tw = B.text_layer(text, AMIRI, 76, CHOC).width - 32
    cx = 540 - 36
    B.put_text(im, text, cx, 340, AMIRI, 76, CHOC, t, t0, .8, "wipe_r")
    badge(im, n, int(cx + tw / 2 + 66), 340, t, t0 - .1, 76)

def cartouche(im, text, alpha):
    """Cartouche ivoire derrière le titre et son badge (lisibilité sur le pantalon du gros plan)."""
    if alpha <= 0.01: return
    tw = B.text_layer(text, AMIRI, 76, CHOC).width - 32; cx = 540 - 36; bx = int(cx + tw / 2 + 66)
    box = (int(cx - tw / 2 - 46), 340 - 66, bx + 38 + 36, 340 + 66)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 8, box[2], box[3] + 8), 48, fill=(60, 36, 20, int(70 * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); d.rounded_rectangle(box, 48, fill=IVORY + (int(244 * alpha),))
    base = im.convert("RGBA"); base.alpha_composite(sh); base.alpha_composite(lay); im.paste(base.convert("RGB"))

def s_tip1(t):
    im = stage_bg(); title(im, 1, "بيّني الخصر", t, T("بيّني") - .05)
    t_sw = T("جرّبي") - .1                    # « جرّبي تدخّلي الفوقاني » : on passe à la comparaison
    SC1 = .50
    q = pr(t, t_sw, .8, easeio); s_c = lerp(S0, SC1, q)
    pa = pr(t, T_TIP1 + .30, .6, back)
    place(im, "02a_taille_dehors", lerp(540, 300, q), GROUND, s_c, clamp(pa * 1.5))
    if q > 0: place(im, "02b_taille_rentree", lerp(1000, 790, q), GROUND, SC1, clamp(q * 1.5))
    # ligne discrète au niveau de la ceinture (sur « ولو غير من القدّام »)
    y_belt = GROUND - 924 * SC1
    lp = pr(t, T("ولو") - .05, .9)
    if lp > 0:
        d = ImageDraw.Draw(im); x0, x1 = 90, 90 + 900 * lp
        d.line((x0, y_belt, x1, y_belt), fill=OCRE, width=4)
        for k in range(int(x0), int(x1), 26): d.line((k + 14, y_belt - 2, k + 26, y_belt - 2), fill=IVORY, width=1)
        d.ellipse((x1 - 8, y_belt - 8, x1 + 8, y_belt + 8), fill=OCRE)
    # anneau sur la taille rentrée (sur « هكّا كتبان بداية الرجلين »)
    rp = pr(t, T("هكّا") - .05, .6, back)
    if rp > 0.02:
        pulse = 1 + .06 * math.sin((t - T("هكّا")) * 5)
        r = int(88 * rp * pulse); cx, cy = 790, int(y_belt + 12)
        ImageDraw.Draw(im).ellipse((cx - r, cy - int(r * .55), cx + r, cy + int(r * .55)), outline=OCRE, width=5)
    return im

def s_tip2(t):
    im = stage_bg()
    zoom = pr(t, T("خصوصاً"), T("الخياط") - T("خصوصاً"), easeio)          # on se rapproche du bas du pantalon
    s = lerp(S0, .625, zoom)
    t_fix = T("الخياط") - .15
    x = pr(t, t_fix, .7, easeio)
    pa = pr(t, T_TIP2 + .25, .6)
    cx = 540
    place(im, "03b_longueur_ajuste", cx, GROUND, s, clamp(pa * 1.4) if t < t_fix else 1.0)    # dessous : version ajustée
    if x < 1: place(im, "03a_longueur_trop_long", cx, GROUND, s, (clamp(pa * 1.4) if t < t_fix else 1.0) * (1 - x), shad=False)
    det = pr(t, T("جرّبيه") - .15, .7, easeio)
    if det > 0:
        sp = sprite("03c_ourlet_detail"); m = META["03c_ourlet_detail"]
        sd = lerp(1.05, 1.22, pr(t, T("جرّبيه"), 3.4))
        w, h = int(sp.width * sd), int(sp.height * sd)
        img = sp.resize((w, h), Image.LANCZOS)
        bg = stage_bg(arch=False, ground=1340)
        ov = bg; B.paste(ov, img, 540 - m["cx"] * sd, 1330 - h + 10, 1.0)
        im = Image.blend(im, ov, clamp(det))
        cartouche(im, "عدّلي الطول مع الصباط", clamp(det))
    title(im, 2, "عدّلي الطول مع الصباط", t, T("شوفي") - .05)
    return im

def s_tip3(t):
    im = stage_bg(); title(im, 3, "قرّبي لون السروال والصباط", t, T("قرّبي") - .05)
    pa = pr(t, T_TIP3 + .25, .6)
    sw = pr(t, T("بوطينات") - .25, .6, easeio)
    place(im, "03b_longueur_ajuste", 540, GROUND, S0, clamp(pa * 1.4))     # = 04b (même image)
    if sw < 1: place(im, "04a_couleur_ivoire", 540, GROUND, S0, clamp(pa * 1.4) * (1 - sw), shad=False)
    # ligne continue : repère vertical de la ceinture jusqu'au sol, qui se trace sur « خط متواصل »
    lp = pr(t, T("خط"), 1.1, easeio)
    if lp > 0:
        x = 540 + 150; y0 = GROUND - 924 * S0 - 6; y1 = lerp(y0, GROUND - 8, lp); d = ImageDraw.Draw(im)
        d.line((x, y0, x, y1), fill=OCRE, width=5); d.ellipse((x - 9, y0 - 9, x + 9, y0 + 9), fill=OCRE)
        if lp > .98: d.ellipse((x - 9, y1 - 9, x + 9, y1 + 9), fill=OCRE)
    return im

def s_free(t):
    im = stage_bg()
    sl = pr(t, T_FREE + .1, 1.0, easeio)
    sc = S0
    w_al = 1 - pr(t, T("اللبسة", T("المهم")) - .2, .5)
    place(im, "05_final_mouvement", lerp(900, 540, sl), GROUND, sc, clamp(sl * 1.4) * w_al)
    jp = pr(t, T("اللبسة", T("المهم")) - .2, .6, easeio)
    if jp > 0: place(im, "06_jean", 540, GROUND, S0, clamp(jp), shad=jp < .5)
    txt = "اختاري اللي كيعجبك وكيْريحك"; tw = B.text_layer(txt, AMIRI, 64, CHOC).width
    B.put_text(im, txt, 540 + 34, 340, AMIRI, 64, CHOC, t, T("المهم") - .05, .9, "wipe_r")
    hp = pr(t, T("تبقاي"), .6, back)
    if hp > 0.02: heart(im, 540 + 34 - tw / 2 - 40, 340, 2.0 * hp, BORD)
    return im

def s_cta(t):
    """Écran final, étagé avec des espaces nets (zone de sécurité 270 → 1370 px) :
    logo 280–540 · signature 578–622 · miniatures 670–960 · titre ≈1000–1100 · sous-ligne ≈1125–1195 · bouton ≈1235–1335."""
    im = B.bg_bord(); d = ImageDraw.Draw(im)
    d.ellipse((-300, 1200, 700, 2200), fill=(143, 88, 44)); d.ellipse((560, -250, 1360, 550), fill=(143, 88, 44))
    lp = pr(t, T_CTA + .2, .9)
    B.paste_c(im, B.logo_img(460), 540, 410 - (1 - lp) * 24, lp)
    B.put_text(im, "White Friday sans regret — avec IN&OUT", 540, 600, PLAY, 34, SAND, t, T_CTA + .5, .6, "rise", "SemiBold")
    for i, (n, ts) in enumerate([("07_pantalon_fiche", T("ملخّص")), ("08_jean_fiche", T("النصائح"))]):
        p = pr(t, ts - .05, .7, back)
        if p <= 0.02: continue
        img = B.cached(("cta3", n), lambda n=n: B.window(ref_img(n), 270, 280))
        B.card(im, img, 300 + i * 480, 810 + (1 - clamp(p)) * 120, clamp(p * 1.4), 1.0, 24)
    B.put_text(im, "كتبي GUIDE فالتعليقات", 540, 1040, AMIRI, 80, IVORY, t, T("كتبي") - .05, .9, "wipe_r")
    B.put_text(im, "النصائح وروابط السراول", 540, 1172, AMIRI, 60, SAND, t, T("فالتعليقات") - .05, .8, "wipe_r")
    B.chip(im, "GUIDE", 540, 1308, BORD, IVORY, t, T("ونصيفط") - .1, 44)
    return im

SCENES = [(0.0, s_hook, None, 0), (T_SIG, s_sig, "wipe_up", .6), (T_TIP1, s_tip1, "push_l", .6), (T_TIP2, s_tip2, "zoom", .7),
          (T_TIP3, s_tip3, "push_u", .6), (T_FREE, s_free, "iris", .7), (T_CTA, s_cta, "wipe_up", .6)]
B.SCENES = SCENES
B.DUR = DUR2

def subs2(im, t):
    """Sous-titres karaoké (même rendu que l'épisode 1) remontés pour rester hors de la zone de légende Instagram."""
    for st, en, words in B.CHUNKS:
        if st <= t < en:
            latin = B._is_latin(words[0]["w"]); size = 78
            f = B.font(CAIRO, size, "Bold"); d0 = ImageDraw.Draw(Image.new("RGB", (10, 10))); gap = 26
            ws = [d0.textlength(w["w"], font=f) for w in words]; tot = sum(ws) + gap * (len(ws) - 1)
            if tot > 940: size = int(size * 940 / tot); f = B.font(CAIRO, size, "Bold"); ws = [d0.textlength(w["w"], font=f) for w in words]; tot = sum(ws) + gap * (len(ws) - 1)
            layer = Image.new("RGBA", (W, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
            x = (W - tot) / 2 if latin else (W + tot) / 2
            for i, w in enumerate(words):
                col = B.YELLOW if t >= w["start"] - .02 else IVORY
                if latin: d.text((x, 95), w["w"], font=f, fill=col + (255,), anchor="lm", stroke_width=7, stroke_fill=(40, 39, 34, 255)); x += ws[i] + gap
                else: d.text((x, 95), w["w"], font=f, fill=col + (255,), anchor="rm", stroke_width=7, stroke_fill=(40, 39, 34, 255)); x -= ws[i] + gap
            k = ease((t - st) / .12)
            im = im.convert("RGBA"); im.alpha_composite(B.with_alpha(layer, clamp(k)) or layer, (0, SUB_Y + int((1 - k) * 14)))
            return im.convert("RGB")
    return im

def render(i):
    t = i / FPS
    im = subs2(B.overlays(B.compose(t), i), t)
    im.save(os.path.join(R2, "out", "frames", f"f{i:05d}.jpg"), quality=92)
    return i

def main():
    os.makedirs(os.path.join(R2, "out", "frames"), exist_ok=True)
    n = int(DUR2 * FPS)
    idx = [int(a) for a in sys.argv[1:] if a.isdigit()]
    todo = idx or list(range(n))
    with Pool(4) as p:
        for k, _ in enumerate(p.imap_unordered(render, todo, chunksize=8)):
            if k % 300 == 0: print(k, "/", len(todo), flush=True)

if __name__ == "__main__":
    print("durée avant 1,1× : %.2f s ; scènes :" % DUR2, [(round(s[0], 2), s[1].__name__) for s in SCENES])
    main()
