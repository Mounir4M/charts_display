#!/usr/bin/env python3
"""Reel 02 — sound design (woosh + tonalités synthétisés, sans droit d'auteur), mixage (voix + jingle + nappe + sfx avec ducking)
et export 1,1× (setpts + atempo : la hauteur de la voix est conservée). Usage : python3 finalize2.py → out/reel_02_v1.mp4"""
import os, sys, json, subprocess
R2 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R2)
import build2 as X                      # patch des horodatages de l'épisode 2 dans le moteur de l'épisode 1
sys.path.insert(0, os.path.join(R2, "..", "reel"))
import sfx as S
B = X.B; T, E = X.T, X.E; SPEED = 1.1
S.DUR = X.DUR2

def events():
    ev = []
    add = lambda t, y, name: ev.append((float(t), y, name))
    wo = S.woosh
    # accroche : sujet puis aperçu des trois comparaisons
    add(0.12, S.pop(659.25, .16), "sujet")
    for i, (w, f) in enumerate([("تشوفيهم", 784), ("قبل", 880), ("تشري", 988)]): add(T(w) + .04, S.pop(f, .20), f"aperçu comparaison {i+1}")
    # signature : le jingle couvre l'entrée (pas de woosh)
    add(X.T_TIP1, wo(.6, "down", 3600, 500), "push → conseil 1")
    add(X.T_TIP1 + .40, S.pop(784, .20), "sujet conseil 1")
    add(T("جرّبي") - .05, wo(.5, "up", 500, 3200, .24), "comparaison : 02b arrive")
    add(T("ولو") - .02, S.tone(1318.5, .30, .14, ((1, 1), (2, .25)), 6), "ligne de ceinture")
    add(T("هكّا"), S.pop(1046.5, .18), "anneau taille")
    add(X.T_TIP2, wo(.75, "up", 350, 2600), "fondu-zoom → conseil 2")
    add(X.T_TIP2 + .45, S.pop(784, .20), "sujet conseil 2")
    add(T("الخياط") - .15, wo(.55, "up", 450, 3000, .22), "ourlet ajusté")
    add(T("جرّبيه") - .15, wo(.7, "up", 400, 3400, .24), "gros plan ourlet")
    add(X.T_TIP3, wo(.6, "up", 450, 3400), "push → conseil 3")
    add(X.T_TIP3 + .45, S.pop(784, .20), "sujet conseil 3")
    add(T("بوطينات") - .25, S.tone(1174.7, .28, .15, ((1, 1), (2, .3)), 6), "bottines camel")
    add(T("خط"), wo(.9, "up", 500, 2800, .18), "ligne continue")
    add(X.T_FREE, wo(.75, "up", 400, 3000), "iris → liberté de choix")
    add(X.T_FREE + .15, wo(.6, "down", 3000, 600, .18), "tenue en mouvement")
    add(T("تبقاي"), S.pop(880, .18), "cœur")
    add(T("اللبسة", T("المهم")) - .2, S.pop(988, .20), "jean")
    add(X.T_CTA, wo(.65, "up", 450, 3600), "wipe → CTA")
    add(X.T_CTA + .25, S.chime(1318.5, 1.1, .16), "logo")
    add(T("ملخّص"), S.pop(784, .20), "miniature pantalon"); add(T("النصائح"), S.pop(988, .20), "miniature jean")
    add(T("ونصيفط") - .1, S.tone(1568, .25, .15, ((1, 1), (2, .2)), 7), "GUIDE")
    return sorted(ev, key=lambda e: e[0])

def main():
    ev = events(); track = S.build_track(ev)
    wav = os.path.join(R2, "sfx_track_ep2.wav"); S.write_wav(wav, track)
    json.dump([(round(t, 3), n) for t, _, n in ev], open(os.path.join(R2, "sync", "sfx_events2.json"), "w"), ensure_ascii=False, indent=1)
    print(len(ev), "événements sonores")
    tim = X.TIM; jingle_ms = int(round(tim["jingle_at"] * 1000))
    fc = ("[1:a]volume=1.0,asplit=2[v][vsc];[2:a]adelay=%d|%d,volume=.9[j];"
          "[3:a]volume=.02,lowpass=f=420,tremolo=f=.22:d=.7[m];"
          "[4:a]aresample=48000,volume=.55,highpass=f=250[s0];"
          "[s0][vsc]sidechaincompress=threshold=0.015:ratio=12:attack=5:release=220:makeup=1[sd];"
          "[v][j][m][sd]amix=inputs=4:normalize=0:duration=longest,loudnorm=I=-16:TP=-1.5,atempo=%s[a]" % (jingle_ms, jingle_ms, SPEED))
    out = os.path.join(R2, "out", "reel_02_v1.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", os.path.join(R2, "out", "frames", "f%05d.jpg"),
           "-i", os.path.join(R2, "voiceover_ep2_v2.wav"), "-i", os.path.join(R2, "..", "reel", "jingle", "signature_jingle.wav"),
           "-f", "lavfi", "-t", str(X.DUR2), "-i", "sine=f=196:sample_rate=44100", "-i", wav,
           "-filter_complex", fc, "-filter:v", "setpts=PTS/%s,fps=30" % SPEED,
           "-map", "0:v", "-map", "[a]", "-t", "%.3f" % (X.DUR2 / SPEED), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
           "-preset", "medium", "-c:a", "aac", "-b:a", "192k", out]
    subprocess.run(cmd, check=True); print("→", out)

if __name__ == "__main__":
    main()
