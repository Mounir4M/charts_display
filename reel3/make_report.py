#!/usr/bin/env python3
"""Rapport pour Btissam : coupes, écarts avec le script, mots incertains, passages non sous-titrés. Sortie : out/rapport_montage.md"""
import json, os, re
R = os.path.dirname(os.path.abspath(__file__)); Wk = os.path.join(R, "work")
A = json.load(open(os.path.join(Wk, "aligned_script.json"))); ED = json.load(open(os.path.join(Wk, "edl.json"))); WT = json.load(open(os.path.join(Wk, "words_timed.json")))
G = {g["g"]: g for g in A["groups"]}; SW = A["script_words"]
def tc(s): return f"{int(s//60)}:{s%60:04.1f}"
def o(s):
    for e in ED["edl"]:
        if e["src_in"] - 1e-6 <= s <= e["src_in"] + e["dur"] + 1e-6: return e["t_out"] + (s - e["src_in"])
src_total = 235.16; dur = ED["duration"]
L = ["# Rapport de montage — IMG_3258 (Décrypt'Shop · bordeaux)", "",
     f"- Durée source 3 min 55 s → **{int(dur//60)} min {dur%60:04.1f} s** après montage (voix 100,8 s de parole utile dans la source).",
     "- Voix : débruitée (RNNoise), égalisée légèrement, compressée, **−14 LUFS**, crête vraie ≤ −1,5 dBTP.",
     f"- Image retournée horizontalement (enseigne lisible), recadrage alternant 100 % / 108 % à chaque coupe pour des raccords fluides. Décalage image/voix corrigé de {ED.get('av_offset',0.12)*1000:.0f} ms (lèvres en avance sur la voix, micro-cravate).", "",
     "## 1. Coupes (temps de la vidéo source)", "", "| # | Source (début → fin) | Durée | Groupes de souffle |", "|---|---|---|---|"]
for i, e in enumerate(ED["edl"]): L.append(f"| {i+1} | {tc(e['src_in'])} → {tc(e['src_in']+e['dur'])} | {e['dur']:.1f} s | {', '.join(str(g) for g in e['groups'])} |")
L += ["", "**Silences supprimés** : tout ce qui est hors de ces segments (≈ 132 s de pauses, jusqu'à 39 s d'affilée).", "",
      "**Hésitations / faux départs / bruits retirés** (texte tel que reconnu, donc approximatif) :", ""]
for d in ED["dropped"]: L.append(f"- {tc(d['start'])} → {tc(d['end'])} : « {d['asr']} »")
L += ["", "Répétitions : aucune phrase du script n'a été entendue deux fois ; je ne peux pas détecter de répétition *à l'intérieur* d'un même souffle sans transcription fine.", ""]
# passages non sous-titrés
sub_groups = {w["g"] for w in WT}; kept = {g for e in ED["edl"] for g in e["groups"]}
L += ["## 2. Passages conservés mais SANS sous-titre (paroles hors script — texte à fournir par Btissam)", "", "| Source | Durée | Ce que les modèles ont entendu (non fiable) |", "|---|---|---|"]
tot = 0
for gi in sorted(kept):
    if gi not in sub_groups:
        g = G[gi]; d = g["end"] - g["start"]; tot += d; L.append(f"| {tc(g['start'])} → {tc(g['end'])} | {d:.1f} s | {g['asr']} |")
L += ["", f"Total non sous-titré : **{tot:.0f} s** sur ≈ {sum(e['dur'] for e in ED['edl']):.0f} s montées. Rien n'est affiché à l'écran pour ces passages (aucune phrase non prononcée).", ""]
# écarts script
lines = {}
for i in A["skipped"]: lines.setdefault(SW[i]["line"], []).append(SW[i]["w"])
L += ["## 3. Écarts avec le script", "", "**Mots du script non retrouvés dans l'audio (donc non affichés)** :", ""]
for l, w in sorted(lines.items()): L.append(f"- Ligne {l} ({len(w)} mots) : {' '.join(w)}")
L += ["", "**Passage improvisé sous-titré** (les deux modèles s'accordent ; à valider) :", ""]
for g in A["groups"]:
    if any(w["line"] == 0 for w in g["words"]): L.append(f"- {tc(g['start'])} → {tc(g['end'])} : « {' '.join(w['w'] for w in g['words'])} » (non présent dans le script)")
L += ["", "## 4. Mots incertains à valider (sous-titre affiché mais peu d'appui acoustique)", "",
      "Un mot est « incertain » quand ni le petit ni le grand modèle ne l'a reconnu avec assez de ressemblance (appui < 0,50). L'orthographe est celle du script ; **le placement dans le temps est estimé** (± 0,15 s).", "",
      "| Temps vidéo montée | Source | Mot | Ligne du script | Appui |", "|---|---|---|---|---|"]
unc = [w for w in WT if w["ev"] < 0.5]
for w in unc: L.append(f"| {o(w['start']):.1f} s | {tc(w['start'])} | {w['w']} | {w['line'] if w['line'] else 'hors script'} | {w['ev']:.2f} |")
L += ["", f"**{len(unc)} mots incertains sur {len(WT)} affichés** ({100*len(unc)/len(WT):.0f} %). Les autres ont au moins un appui partiel ≥ 0,50, ce qui ne garantit pas qu'ils soient exacts : relire l'ensemble.", ""]
open(os.path.join(R, "out", "rapport_montage.md"), "w").write("\n".join(L)); print("rapport écrit :", len(L), "lignes ;", len(unc), "mots incertains /", len(WT))
