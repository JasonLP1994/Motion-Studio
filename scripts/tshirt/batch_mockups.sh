#!/bin/bash
# Varied mock-ups per design: one white-shirt model, one black-shirt model, one black flat lay.
# Flat lays need their collar given (the neck opening is black-on-black): b1 154, b4 192, b5 195, b6 173.
cd "$(dirname "$0")/../.."
B=inputs/culturejacked/blank
declare -A FLAT_COLLAR=([b1]=154 [b4]=192 [b5]=195 [b6]=173)
while read n white black flat; do
  L=renders/tshirt/batch5/CultureJacked_${n}_v1_white-and-light-shirts.png
  K=renders/tshirt/batch5/CultureJacked_${n}_v1_black-shirts.png
  O=renders/tshirt/batch5/mockups_$n; rm -rf $O; mkdir -p $O
  python3 -I scripts/tshirt/place_mockup.py $B/$white.png $L $O/woman.png 0.78 -0.47
  python3 -I scripts/tshirt/place_mockup.py $B/$black.png $K $O/seated.png 0.78 -0.47
  python3 -I scripts/tshirt/place_mockup.py $B/$flat.png $K $O/product.png 0.40 -0.47 ${FLAT_COLLAR[$flat]}
done <<'LIST'
01_please-verify-your-freedom w4 b3 b1
02_i-didnt-steal-it-i-prompted-it w1 b2 b6
03_make-america-real-estate-again w6 b3 b4
04_hollywood-vs-the-internet w2 b2 b5
05_saint-nigel-of-brexit w3 b3 b6
LIST
echo ALLMK
