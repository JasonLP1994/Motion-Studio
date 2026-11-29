#!/bin/bash
# Finish the weapon title sequence: rendered real frames -> RIFE in-betweens -> AI upscale -> camera look ->
# B&W grade (brand lime kept), tracked white annotations, text cards -> encode with the soundtrack.
# Never overwrites: bash scripts/mech/weapons_finish.sh v1
set -e; cd "$(dirname "$0")/../.."
V=${1:-v1}; SRC=renders/frames/weapons-full-v1; SEQ=renders/frames/weapons-seq-v1; UP=renders/frames/weapons-up-v1
LOOK=renders/frames/weapons-look-v1; COMP=renders/frames/weapons-comp-$V; ANN=work/weapons/annotations-v2.json
SND=renders/frames/weapon-sound/weapon-sound-v1.wav; OUT=renders/phillips-digital-weapon-titles-$V.mp4
[ -e "$OUT" ] && { echo "exists: $OUT"; exit 1; }
if [ ! -e "$LOOK/f_0900.png" ]; then
  mkdir -p "$SEQ" "$UP"
  for f in "$SRC"/d_*.png; do n=$(basename "$f" .png); [ -e "$SEQ/f_${n#d_}.png" ] || ln "$f" "$SEQ/f_${n#d_}.png"; done
  PYTHONPATH=tools/rife tools/ai-venv/bin/python scripts/ai/interpolate.py --fill "$SEQ" --threads 4
  echo "sequence: $(ls "$SEQ" | wc -l) frames"
  tools/ai-venv/bin/python scripts/ai/upscale.py "$SEQ" "$UP" 1920 1080 --model fast --threads 4 --skip-existing
  rm -rf "$SEQ"
  tools/ai-venv/bin/python scripts/post/finish_look.py "$UP" "$LOOK" --delete-src --vig 0.30
fi
tools/ai-venv/bin/python scripts/post/weapon_comp.py "$LOOK" "$COMP" "$ANN" 1 900
ffmpeg -v error -framerate 30 -start_number 1 -i "$COMP/f_%04d.png" -i "$SND" -map 0:v -map 1:a \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 320k -shortest "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
echo "DONE $OUT"
