#!/usr/bin/env python3
"""Reel 03 — composition : éléments détourés devant Btissam (jamais sur son visage ni sur les sous-titres) + sous-titres darija synchronisés.
Entrées : work/base.mp4 (images extraites dans work/frames_in), work/words_timed.json, work/edl.json, work/face.json, assets/cut/*.png
Sortie : work/frames_out/*.jpg"""
import os, sys, json, math, re
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work"); AS = os.path.join(R, "assets", "cut")
W, H, FPS = 1080, 1920, 30
FONTS = os.path.join(R, "..", "reel", "fonts"); CAIRO = os.path.join(FONTS, "Cairo%5Bslnt%2Cwght%5D.ttf")
YELLOW, IVORY, NOIR = (244, 196, 66), (248, 239, 234), (40, 39, 34)
EDL = json.load(open(os.path.join(Wk, "edl.json")))["edl"]
WORDS = json.load(open(os.path.join(Wk, "words_timed.json")))
FACE = json.load(open(os.path.join(Wk, "face.json")))
NFR = int(round(json.load(open(os.path.join(Wk, "edl.json")))["duration"] * FPS))

def s2o(s):
    for e in EDL:
        if e["src_in"] - 1e-6 <= s <= e["src_in"] + e["dur"] + 1e-6: return e["t_out"] + (s - e["src_in"])
    raise ValueError(s)
for w in WORDS: w["o0"] = s2o(w["start"]); w["o1"] = s2o(min(w["end"], max(e["src_in"] + e["dur"] for e in EDL if e["src_in"] <= w["start"] <= e["src_in"] + e["dur"])))

def norm(w): return re.sub(r"[ً-ْـ]", "", w).replace("أ", "ا").replace("إ", "ا")
def find(line, word, nth=0):
    c = [w for w in WORDS if w["line"] == line and norm(w["w"]) == norm(word)]
    return c[nth]

# ---- éléments : (début, fin, délai après fin, [(asset, emplacements préférés)])
SPEC = [
 (("1", "اللوك"), ("1", "فالستوري"), 0.6, [("look_cluster", "R")]),
 ((3, "الألوان"), (3, "الألوان"), 2.0, [("pairs", "R")]),
 ((4, "البوردو"), (4, "الإكرو"), 1.4, [("cover_cluster", "R")]),
 ((4, "الدافئ"), (4, "الدافئ"), 0.5, [("sw1", "BL")]),
 ((4, "البارد"), (4, "الغامق"), 0.4, [("sw2", "BL")]),
 ((4, "والناعم"), (4, "والناعم"), 0.9, [("sw3", "BL")]),
 ((5, "فالسروال"), (5, "فالسروال"), 0.9, [("trousers", "R")]),
 ((5, "فالساك"), (5, "فالساك"), 0.9, [("bag", "BL")]),
 ((5, "الفوقاني"), (5, "الفوقاني"), 0.9, [("blouse", "BL")]),
 ((6, "القصّة"), (6, "والتناسب"), 1.3, [("morpho", "BC")]),
 ((7, "القميجة"), (7, "القميجة"), 0.7, [("blouse", "BL")]),
 ((7, "محدّد"), (7, "فالخصر"), 0.5, [("w_X", "R")]),
 ((12, "بالحجاب"), (12, "أو"), 0.2, [("woman_hijab", "R")]),
 ((12, "بلا"), (12, "حجاب"), 0.5, [("woman_left", "R")]),
 ((12, "وبصباط"), (12, "بكعب"), 0.5, [("shoes", "BR")]),
 ((12, "نهارك"), (12, "كيريّحك"), 0.6, [("watch", "BL"), ("earrings", "BR")]),
 ((14, "سجّلي"), (14, "الفيديو"), 0.6, [("icon_bookmark", "BL")]),
 ((14, "وتابعيني"), (14, "للمزيد"), 0.5, [("icon_follow", "BR")]),
]
SLOTS = {"R": (790, 490, 1040, 1050), "BL": (40, 1075, 520, 1360), "BR": (560, 1075, 1040, 1360), "BC": (110, 1095, 970, 1345), "L": (40, 490, 240, 1050)}

def load_asset(name):
    if name == "pairs":
        ims = [Image.open(os.path.join(AS, f"pair{i}.png")).convert("RGBA") for i in range(1, 5)]
        w = max(i.width for i in ims); h = sum(i.height + 14 for i in ims); out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
        for i in ims: out.paste(i, ((w - i.width) // 2, y), i); y += i.height + 14
        return out
    if name == "morpho":
        ims = [Image.open(os.path.join(AS, f"icon_{k}.png")).convert("RGBA") for k in "AVHXO"]
        hh = max(i.height for i in ims); out = Image.new("RGBA", (sum(i.width for i in ims) + 40 * 4, hh), (0, 0, 0, 0)); x = 0
        for i in ims: out.paste(i, (x, hh - i.height), i); x += i.width + 40
        return out
    return Image.open(os.path.join(AS, name + ".png")).convert("RGBA")
ASSETS = {}
def asset(name):
    if name not in ASSETS: ASSETS[name] = load_asset(name)
    return ASSETS[name]

def face_box(t):
    i = min(int(t * FACE["fps"]), len(FACE["boxes"]) - 1); x, y, w, h = FACE["boxes"][i]
    return (x - 30, y - 30, x + w + 30, y + h + 30)
def hit(a, b): return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])

def fit(img, slot_rect, maxw=None, cap=2.2):
    sx0, sy0, sx1, sy1 = slot_rect; sw, sh = sx1 - sx0, sy1 - sy0
    return min(sw / img.width, sh / img.height, (maxw or 9999) / img.width, cap)

# ---- planification des éléments (une fois) : fenêtres temporelles et emplacements sans visage
PLAN = []
for (sl, sw), (el, ew), after, items in SPEC:
    a = find(int(sl), sw); b = find(int(el), ew, 0 if (el, ew) != (9, "سروال") or True else 0)
    if int(el) == 9 and ew == "سروال" and sw == "البلايزر": b = find(9, "سروال")
    t0 = max(0, a["o0"] - 0.12); t1 = b["o1"] + after
    if t1 < t0 + 1.0: t1 = t0 + 1.0
    used = []
    for name, slot in items:
        img = asset(name); cands = [slot] + [s for s in ("R", "BL", "BR") if s != slot]
        chosen = None
        for c in cands:
            if c in [u for u in used]: continue
            rect = SLOTS[c]; s = fit(img, rect, cap=3.2 if name.startswith('icon_') else 2.2); w, h = img.width * s, img.height * s
            cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
            box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            if all(not hit(box, face_box(t)) for t in np.arange(t0, t1, 0.1)): chosen = (c, s, box); break
        if chosen is None:
            c = slot; rect = SLOTS[c]; s = fit(img, rect, cap=2.2) * 0.8; w, h = img.width * s, img.height * s; cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
            chosen = (c, s, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
        used.append(chosen[0]); PLAN.append({"name": name, "t0": t0, "t1": t1, "slot": chosen[0], "scale": chosen[1], "box": chosen[2]})

# deux éléments dont les boîtes se chevauchent ne coexistent jamais : le premier s'efface avant l'arrivée du suivant
for i, p in enumerate(PLAN):
    for q in PLAN[i + 1:]:
        if q["t0"] > p["t0"] and q["t0"] < p["t1"] + 0.3 and hit(p["box"], q["box"]): p["t1"] = max(p["t0"] + 0.7, q["t0"] - 0.3)

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def shadow_of(img, blur=14):
    key = ("sh", id(img))
    if key not in ASSETS:
        a = img.getchannel("A"); sh = Image.new("RGBA", (img.width + 80, img.height + 80), (0, 0, 0, 0)); sh.paste((60, 30, 20, 120), (40, 52), a)
        ASSETS[key] = sh.filter(ImageFilter.GaussianBlur(blur))
    return ASSETS[key]

def draw_elements(im, t):
    for p in PLAN:
        if not (p["t0"] <= t <= p["t1"] + 0.3): continue
        a_in = ease((t - p["t0"]) / 0.35); a_out = 1 - ease((t - p["t1"]) / 0.25); al = max(0.0, min(a_in, a_out))
        if al <= 0.01: continue
        base = asset(p["name"]); s = p["scale"] * (0.82 + 0.18 * a_in) * (1 - 0.04 * (1 - a_out))
        key = ("rs", p["name"], round(s, 3))
        if key not in ASSETS:
            rs = base.resize((max(2, int(base.width * s)), max(2, int(base.height * s))), Image.LANCZOS)
            if s > 1.3: rs = rs.filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))
            ASSETS[key] = rs
        el = ASSETS[key]; bx = (p["box"][0] + p["box"][2]) / 2; by = (p["box"][1] + p["box"][3]) / 2 + (1 - a_in) * 26
        x, y = int(bx - el.width / 2), int(by - el.height / 2)
        shd = shadow_of(el); sh2 = shd.copy(); sh2.putalpha(sh2.getchannel("A").point(lambda v: int(v * al)))
        im.alpha_composite(sh2, (x - 40, y - 40) if x - 40 >= 0 and y - 40 >= 0 else (max(0, x - 40), max(0, y - 40)))
        e2 = el.copy(); e2.putalpha(e2.getchannel("A").point(lambda v: int(v * al))); im.alpha_composite(e2, (max(0, x), max(0, y))) if x >= 0 and y >= 0 else im.paste(e2, (x, y), e2)

# ---- sous-titres
def chunks():
    out = []
    groups = {}
    for w in WORDS: groups.setdefault(w["g"], []).append(w)
    for g, ws in groups.items():
        cur = []
        def close():
            nonlocal cur
            if cur: out.append(cur); cur = []
        for w in ws:
            if cur and w["line"] != cur[-1]["line"]: close()
            cur.append(w)
            L = sum(len(norm(x["w"])) for x in cur)
            if len(cur) == 3 or (len(cur) == 2 and L >= 14): close()
        close()
    res = []
    for k, c in enumerate(out):
        st = c[0]["o0"] - 0.05; en = c[-1]["o1"] + 0.16
        nxt = out[k + 1][0]["o0"] - 0.05 if k + 1 < len(out) else 1e9
        res.append((st, min(en, nxt) if nxt - c[-1]["o1"] < 0.4 else en, c))
    return res
CH = chunks()
_f = {}
def font(size):
    if size not in _f:
        f = ImageFont.truetype(CAIRO, size)
        try: f.set_variation_by_name("Bold")
        except Exception: pass
        _f[size] = f
    return _f[size]
def draw_subs(im, t):
    for st, en, ws in CH:
        if st <= t < en:
            latin = bool(re.match(r"[A-Za-z]", ws[0]["w"])); size = 76; f = font(size); d0 = ImageDraw.Draw(Image.new("RGB", (10, 10))); gap = 26
            wd = [d0.textlength(w["w"], font=f) for w in ws]; tot = sum(wd) + gap * (len(ws) - 1)
            if tot > 940: size = int(size * 940 / tot); f = font(size); wd = [d0.textlength(w["w"], font=f) for w in ws]; tot = sum(wd) + gap * (len(ws) - 1)
            lay = Image.new("RGBA", (W, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = (W - tot) / 2 if latin else (W + tot) / 2
            for i, w in enumerate(ws):
                col = YELLOW if t >= w["o0"] - 0.02 else IVORY
                if latin: d.text((x, 95), w["w"], font=f, fill=col + (255,), anchor="lm", stroke_width=7, stroke_fill=NOIR + (255,)); x += wd[i] + gap
                else: d.text((x, 95), w["w"], font=f, fill=col + (255,), anchor="rm", stroke_width=7, stroke_fill=NOIR + (255,)); x -= wd[i] + gap
            k = ease((t - st) / 0.1); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * k)))
            im.alpha_composite(lay, (0, 1330 + int((1 - k) * 12))); return

def render(i):
    t = i / FPS
    im = Image.open(os.path.join(Wk, "frames_in", f"f{i+1:05d}.jpg")).convert("RGBA")
    draw_elements(im, t); draw_subs(im, t)
    im.convert("RGB").save(os.path.join(Wk, "frames_out", f"f{i:05d}.jpg"), quality=93); return i

if __name__ == "__main__":
    os.makedirs(os.path.join(Wk, "frames_out"), exist_ok=True)
    idx = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(range(NFR))
    if "--plan" in sys.argv:
        for p in PLAN: print(f"{p['t0']:6.2f}–{p['t1']:6.2f}s  {p['name']:14s} {p['slot']:3s} échelle {p['scale']:.2f} boîte {[int(v) for v in p['box']]}")
        sys.exit()
    with Pool(4) as pool:
        for k, _ in enumerate(pool.imap_unordered(render, idx, chunksize=8)):
            if k % 400 == 0: print(k, "/", len(idx), flush=True)
