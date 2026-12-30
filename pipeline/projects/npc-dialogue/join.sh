# join hook + sting + lesson + outro (4K), add sound, then make the 1440p copy
cd /tmp/claude-0/s/749570254930/scratchpad/v17; set -e; O=/home/user/motion_graphics
E="-an -vf scale=3840:2160:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1 -c:v libx264 -preset veryfast -crf 14 -r 30 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 15360"
ffmpeg -v error -y -i /home/user/motion-studio/renders/sting_4k.mp4 $E r/y_s.mp4 & ffmpeg -v error -y -i ../outro/outro.mp4 $E r/y_o.mp4 & wait
(echo "file h00.mp4"; echo "file y_s.mp4"; for i in $(seq -w 0 13); do [ -f r/m${i}b.mp4 ] && echo "file m${i}b.mp4" || echo "file m$i.mp4"; done; echo "file y_o.mp4") > r/cat.txt
python3 - <<'P'
import numpy as np,wave,subprocess
def L(f):
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels());return np.repeat(x,2,1) if x.shape[1]==1 else x
fr=lambda f:int(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout)
fit=lambda x,n:x[:n] if len(x)>=n else np.pad(x,((0,n-len(x)),(0,0)))
y=L('a/yt_n.wav');h=fr('r/h00.mp4')*1600;a=np.concatenate([y[:h],fit(L('../v14/p2/sting.wav'),fr('r/y_s.mp4')*1600),y[h:],fit(L('../v14/p2/outro.wav'),fr('r/y_o.mp4')*1600)])
w=wave.open('a/final.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(a.tobytes());w.close();print('audio s',len(a)/48000)
P
ffmpeg -v error -y -i a/final.wav -af "aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=false,aresample=48000" a/final_l.wav
mkdir -p $O/masters; ffmpeg -v error -y -f concat -safe 0 -i r/cat.txt -i a/final_l.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart $O/masters/NPC_YouTube_4K_master.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width -of csv=p=0 $O/masters/NPC_YouTube_4K_master.mp4; ls -la $O/masters/NPC*
