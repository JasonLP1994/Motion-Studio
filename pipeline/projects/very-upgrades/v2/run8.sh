cd /tmp/claude-0/s/749570254930/scratchpad/v14/p2
python3 mini.py run
for r in "0 4000" "4000 8000" "8000 12000" "12000 15938"; do set -- $r; python3 gfx2.py run $1 $2 > gfx_$1.log 2>&1 & done; wait
printf "file gfx_0.mp4\nfile gfx_4000.mp4\nfile gfx_8000.mp4\nfile gfx_12000.mp4\n" > gcat.txt
ffmpeg -v error -y -f concat -safe 0 -i gcat.txt -c copy gfx8.mp4
echo GFXDONE
