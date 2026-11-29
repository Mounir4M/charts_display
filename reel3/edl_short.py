#!/usr/bin/env python3
"""Version courte (≤ 59 s) : phrases entières du script conservées, groupes de souffle recollés avec une pause de ~0,14 s.
Entrées : work/aligned_script.json, work/words_timed_full.json. Sorties : work/edl.json, work/words_timed.json (mots conservés), work/removed_short.json"""
import json, os
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
A = {g["g"]: g for g in json.load(open(os.path.join(Wk, "aligned_script.json")))["groups"]}
WF = json.load(open(os.path.join(Wk, "words_timed_full.json")))
KEEP = [0, 2, 3, 4, 5, 7, 9, 10, 12, 13, 14, 15, 17, 18, 19, 20, 21, 24, 25, 26, 32, 33, 34, 38, 39, 40, 41, 42, 53, 54, 55, 57]
DROP_LINES = {2, 8, 13}                      # phrases retirées (début de L2 dans g0, fin de L13 dans g42)
END_SNAP = {0: 5.66, 42: 184.66}             # coupe dans le creux d'énergie avant le premier mot de la phrase retirée
PRE, POST, ZOOM_EVERY = 0.06, 0.08, 3.0
edl = []; t = 0.0; since = 0.0; z = 1.0; prev_end = 0.0
for g in KEEP:
    a, b = A[g]["start"], A[g]["end"]
    sa = max(0.0, a - PRE, prev_end); sb = END_SNAP.get(g, b + POST)
    n = max(1, int(round((sb - sa) * 30))); d = n / 30
    if since >= ZOOM_EVERY: z = 1.08 if z == 1.0 else 1.0; since = 0.0
    edl.append({"src_in": round(sa, 3), "src_out": round(sb, 3), "t_out": round(t, 4), "dur": round(d, 4), "groups": [g], "z": z})
    t += d; since += d; prev_end = sb
words = [w for w in WF if w["g"] in KEEP and w["line"] not in DROP_LINES]
json.dump({"edl": edl, "dropped": [], "duration": round(t, 3)}, open(os.path.join(Wk, "edl.json"), "w"), ensure_ascii=False, indent=1)
json.dump(words, open(os.path.join(Wk, "words_timed.json"), "w"), ensure_ascii=False, indent=1)
print(f"{len(edl)} segments, {len(words)} mots, durée 1× = {t:.2f} s → à 1,1× = {t/1.1:.2f} s")
