cd /tmp/claude-0/s/749570254930/scratchpad/v14/p3
python3 ttf.py 1 4 7 & python3 ttf.py 2 8 & python3 ttf.py 3 5 & python3 ttf.py 6 9 & wait
NM=(x Stop_Saying_Very Exhausted_Starving Delighted_Furious Freezing Crucial_Enormous Excellent_Awful Fascinating Quiz_1_to_5 Quiz_6_to_10)
for n in 1 2 3 4 5 6 7 8 9; do ffmpeg -v error -y -i t$n.mp4 -i ../p2/tt9_${n}_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart /home/user/motion_graphics/Very_TikTok_${n}_${NM[$n]}_FullScreen.mp4; done; echo ALLDONE
