#!/usr/bin/env python3
"""Épisode 02 : insère la signature vocale « White Friday sans regret… avec IN&OUT » (extraite de la voix off de l'épisode 1,
même voix) dans la pause qui suit l'accroche, car elle n'est pas dite dans l'enregistrement de l'épisode 2.
Sortie : voiceover_ep2.wav (48 kHz mono) + timing_shift.json (décalage appliqué aux mots après l'insertion)."""
import subprocess, json, os
R = os.path.dirname(os.path.abspath(__file__))
HEAD_END, TAIL_START = 7.17, 7.62          # coupe dans la pause 7.07–7.77 de l'épisode 2
SIG0, SIG1 = 6.10, 9.42                    # « White Friday sans regret… avec IN&OUT » dans l'épisode 1 (6.15–9.39)
JINGLE_GAP, AFTER_GAP = 0.60, 0.12
def ff(*a): subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
src2 = os.path.join(R, "voiceover_src.mp4"); src1 = os.path.join(R, "..", "reel", "voiceover.m4a")
fc = (f"[0:a]atrim=0:{HEAD_END},asetpts=PTS-STARTPTS,afade=t=out:st={HEAD_END-.04}:d=0.04[h];"
      f"aevalsrc=0:d={JINGLE_GAP}:s=48000:c=mono[g1];"
      f"[1:a]atrim={SIG0}:{SIG1},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={SIG1-SIG0-.05}:d=0.05[sig];"
      f"aevalsrc=0:d={AFTER_GAP}:s=48000:c=mono[g2];"
      f"[0:a]atrim=start={TAIL_START},asetpts=PTS-STARTPTS,afade=t=in:d=0.04[t];"
      "[h][g1][sig][g2][t]concat=n=5:v=0:a=1[a]")
ff("-i", src2, "-i", src1, "-filter_complex", fc, "-map", "[a]", "-ar", "48000", "-ac", "1", os.path.join(R, "voiceover_ep2.wav"))
shift = HEAD_END + JINGLE_GAP + (SIG1 - SIG0) + AFTER_GAP - TAIL_START
json.dump({"tail_start": TAIL_START, "shift": round(shift, 3), "jingle_at": round(HEAD_END, 3), "sig_start": round(HEAD_END + JINGLE_GAP, 3),
           "sig_end": round(HEAD_END + JINGLE_GAP + (SIG1 - SIG0), 3)}, open(os.path.join(R, "sync", "timing_shift.json"), "w"), indent=1)
print("décalage après insertion : +%.2f s" % shift)
