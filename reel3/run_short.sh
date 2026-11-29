#!/bin/bash
# Version courte ≤ 59 s : phrases entières, voix à 1,1× (hauteur conservée)
set -e
cd /home/user/charts_display/reel3
python3 edl_short.py
rm -rf work/seg work/frames_in work/frames_out; mkdir -p work/frames_in
SPEED=1.1 python3 make_base.py
ffmpeg -v error -y -i work/base.mp4 -qscale:v 2 work/frames_in/f%05d.jpg
python3 face_track.py
python3 compose.py
ffmpeg -v error -y -framerate 30 -i work/frames_out/f%05d.jpg -i work/voice_final.wav -vf "setpts=PTS/1.1,fps=30" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest out/reel_03_v2_59s.mp4
echo ALLDONE
