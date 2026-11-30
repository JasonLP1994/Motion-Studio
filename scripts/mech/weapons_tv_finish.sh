#!/bin/bash
# Final weapon titles: comp v3 frames + line render overlays + two stretched kaleidoscope interludes + old-TV pass
# (1007 frames, 33.6 s) -> encode with the re-timed soundtrack.
# Never overwrites: bash scripts/mech/weapons_tv_finish.sh v1
set -e; cd "$(dirname "$0")/../.."
V=${1:-v1}; COMP=renders/frames/weapons-comp-v3; LINES=renders/frames/weapons-lines-v1; TV=renders/frames/weapons-tv-$V
SND=renders/frames/weapon-sound/weapon-sound-v2.wav; OUT=renders/phillips-digital-weapon-titles-final-$V.mp4
[ -e "$OUT" ] && { echo "exists: $OUT"; exit 1; }
[ "$(ls "$LINES" | grep -c '^l_')" -ge 900 ] || { echo "line render incomplete"; exit 1; }
tools/ai-venv/bin/python scripts/post/weapon_tv.py "$COMP" "$LINES" "$TV"
ffmpeg -v error -framerate 30 -start_number 1 -i "$TV/f_%04d.png" -i "$SND" -map 0:v -map 1:a \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 320k -shortest "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
echo "DONE $OUT"
