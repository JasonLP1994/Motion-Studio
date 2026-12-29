cd /tmp/claude-0/s/749570254930/scratchpad/v11/p3
while [ "$(cat r_*.log | grep -c done)" -lt 7 ] && pgrep -f "det.py [0-9]" >/dev/null; do sleep 3; done
NM=(x Case_of_the_Extra_Syllable The_T_Sound The_D_Sound The_ID_Sound Sounds_Not_Spelling Interrogation_Quiz Final_Evidence)
for n in 1 2 3 4 5 6 7; do ffmpeg -v error -y -i v$n.mp4 -i n$n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart /home/user/motion_graphics/Detective_TikTok_${n}_${NM[$n]}_FullScreen.mp4 || echo FAIL $n; done; cat r_*.log; echo MUXED
