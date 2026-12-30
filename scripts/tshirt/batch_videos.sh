#!/bin/bash
# Render each design's Etsy video as soon as its three mock-ups exist; also a <3 MB copy for Drive.
cd "$(dirname "$0")/../.."
S=${SCRATCH:-/tmp}
while read n preset; do
  O=renders/tshirt/batch5/mockups_$n
  while [ ! -s $O/product.png ]; do sleep 10; done; sleep 5
  V=renders/tshirt/batch5/CultureJacked_${n}_Etsy_v1
  [ -s ${V}_drive.mp4 ] && { echo "VIDEO $n exists"; continue; }
  python3 -I scripts/tshirt/batch_video.py < /dev/null renders/tshirt/batch5/CultureJacked_${n}_v1_white-and-light-shirts.png \
    inputs/culturejacked/drive5/$n.png $O $V.mp4 $preset
  for spec in "7000k:web" "2100k:drive"; do b=${spec%%:*}; t=${spec##*:}
    ffmpeg -nostdin -y -loglevel error -i $V.mp4 -c:v libx264 -preset slow -b:v $b -pass 1 -passlogfile $S/p_$n -an -f mp4 /dev/null
    ffmpeg -nostdin -y -loglevel error -i $V.mp4 -c:v libx264 -preset slow -b:v $b -pass 2 -passlogfile $S/p_$n -pix_fmt yuv420p -movflags +faststart -an ${V}_$t.mp4
  done
  echo "VIDEO $n done"
done <<'LIST'
01_please-verify-your-freedom surveil
02_i-didnt-steal-it-i-prompted-it glitch
03_make-america-real-estate-again money
04_hollywood-vs-the-internet fight
05_saint-nigel-of-brexit saint
LIST
echo ALLVID
