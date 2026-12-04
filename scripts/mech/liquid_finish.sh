#!/bin/bash
# Finish the liquid titles: rendered real frames -> RIFE in-betweens -> AI upscale -> comp (brand lime grade, smoke,
# vignette, grain, story words, wordmark) -> encode with the soundtrack. Never overwrites: bash scripts/mech/liquid_finish.sh v1
# Partial redo (shots re-rendered into liquid-full-v2): REUSE=renders/frames/liquid-up-v1 RANGES="196-390 1021-1350" bash scripts/mech/liquid_finish.sh v2
#   copies the old upscaled frames outside RANGES and only interpolates/upscales the frames inside them.
set -e; cd "$(dirname "$0")/../.."
V=${1:-v1}; SRC=renders/frames/liquid-full-$V; SEQ=renders/frames/liquid-seq-$V; UP=renders/frames/liquid-up-$V
RANGES=${RANGES:-1-1350}
inr() { for r in $RANGES; do [ "$1" -ge "${r%-*}" ] && [ "$1" -le "${r#*-}" ] && return 0; done; return 1; }
COMP=renders/frames/liquid-comp-$V; SND=renders/frames/liquid-sound/liquid-sound-v1.wav; OUT=renders/phillips-digital-liquid-titles-$V.mp4
[ -e "$OUT" ] && { echo "exists: $OUT"; exit 1; }
if [ ! -e "$UP/f_1350.png" ]; then
  mkdir -p "$UP"
  if [ -n "$REUSE" ]; then for f in "$REUSE"/f_*.png; do n=$(basename "$f" .png); n=$((10#${n#f_})); inr $n || cp --update=none "$f" "$UP/"; done; fi
  for r in $RANGES; do                                   # one folder per range, so RIFE never fills the gap between ranges
    a=${r%-*}; b=${r#*-}; mkdir -p "$SEQ"
    for f in "$SRC"/d_*.png; do n=$(basename "$f" .png); k=$((10#${n#d_})); [ $k -ge $a ] && [ $k -le $b ] || continue; ln -f "$f" "$SEQ/f_${n#d_}.png"; done
    PYTHONPATH=tools/rife tools/ai-venv/bin/python scripts/ai/interpolate.py --fill "$SEQ" --threads 4
    [ $b = 1350 ] && { [ -e "$SEQ/f_1350.png" ] || cp "$SEQ/f_1349.png" "$SEQ/f_1350.png"; }
    tools/ai-venv/bin/python scripts/ai/upscale.py "$SEQ" "$UP" 1920 1080 --model fast --threads 4 --skip-existing
    rm -rf "$SEQ"
  done
fi
tools/ai-venv/bin/python scripts/post/liquid_comp.py "$UP" "$COMP" 1 1350
ffmpeg -v error -framerate 30 -start_number 1 -i "$COMP/f_%04d.png" -i "$SND" -map 0:v -map 1:a \
  -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 320k -shortest "$OUT"
ffmpeg -hide_banner -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
echo "DONE $OUT"
