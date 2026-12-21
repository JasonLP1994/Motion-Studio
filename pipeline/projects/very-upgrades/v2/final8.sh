cd /tmp/claude-0/s/749570254930/scratchpad/v14/p2
while ! grep -q GFXDONE run8.log; do sleep 10; done
set -e
N=$(ffprobe -v error -count_packets -show_entries stream=nb_read_packets -of csv=p=0 gfx8.mp4); echo frames $N; [ "$N" = 15938 ]
O=/home/user/motion_graphics
E="-an -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -r 30 -video_track_timescale 15360"
cutv(){ ffmpeg -v error -y -ss $(python3 -c "print($1/30)") -i gfx8.mp4 -frames:v $(($2-$1)) $E $3; }
( cutv 169 525 q1.mp4; ffmpeg -v error -y -i ../p/y2.mp4 $E q2.mp4; cutv 0 166 q3.mp4; ffmpeg -v error -y -i mini.mp4 $E q5.mp4; ffmpeg -v error -y -i ../p/y4.mp4 $E q7.mp4 ) &
cutv 633 5581 q4.mp4 & cutv 5581 15938 q6.mp4 & wait
for i in 1 2 3 4 5 6 7; do echo "file q$i.mp4"; done > qcat.txt
ffmpeg -v error -y -f concat -safe 0 -i qcat.txt -c copy vid8.mp4
python3 - <<'P'
import numpy as np,wave,json
def L(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)
def fit(x,n): return x[:n] if len(x)>=n else np.pad(x,((0,n-len(x)),(0,0)))
import subprocess
fr=lambda f:int(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout)
y=L('yt9_n.wav');h=json.load(open('hooklen.json'))
a=np.concatenate([y[:h],fit(L('sting.wav'),fr('q2.mp4')*1600),y[h:],fit(L('outro.wav'),fr('q7.mp4')*1600)])
w=wave.open('aud8.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(a.tobytes());w.close();print('aud',len(a)/48000)
P
ffmpeg -v error -y -i aud8.wav -af "alimiter=limit=0.89:attack=3:release=60:level=false" aud8l.wav
ffmpeg -v error -y -i vid8.mp4 -i aud8l.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart $O/masters/Very_Upgrades_YouTube_v8_1440p_master.mp4
cd ../p; python3 tt.py 1 2 3 > tt_a.log 2>&1 & python3 tt.py 4 5 6 > tt_b.log 2>&1 & python3 tt.py 7 8 9 > tt_c.log 2>&1 & wait
NM=(x Stop_Saying_Very Exhausted_Starving Delighted_Furious Freezing Crucial_Enormous Excellent_Awful Fascinating Quiz_1_to_5 Quiz_6_to_10)
for n in 1 2 3 4 5 6 7 8 9; do ffmpeg -v error -y -i tt$n.mp4 -i ../p2/tt9_${n}_n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $O/Very_TikTok_${n}_${NM[$n]}_v2.mp4; done
echo TTDONE
ffmpeg -v error -y -i $O/masters/Very_Upgrades_YouTube_v8_1440p_master.mp4 -c:v libx264 -preset medium -b:v 5.1M -maxrate 8M -bufsize 12M -c:a copy -movflags +faststart $O/Very_Upgrades_YouTube_v8_1440p.mp4
echo ALLDONE
