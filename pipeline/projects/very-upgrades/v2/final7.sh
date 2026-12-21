set -e
cd /tmp/claude-0/s/749570254930/scratchpad/v14/p2
T=$(python3 -c "print(625/30)");E="-c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30"
ffmpeg -v error -y -i gfx.mp4 -frames:v 625 -an $E v1.mp4
ffmpeg -v error -y -ss $T -i gfx.mp4 -an $E v3.mp4
ffmpeg -v error -y -i ../p/y2.mp4 -an -c:v copy v2.mp4; ffmpeg -v error -y -i ../p/y4.mp4 -an -c:v copy v4.mp4
printf "file v1.mp4\nfile v2.mp4\nfile v3.mp4\nfile v4.mp4\n" > vcat.txt
ffmpeg -v error -y -f concat -safe 0 -i vcat.txt -c copy vid7.mp4
# audio timeline: hook | sting audio | lesson | outro audio
ffmpeg -v error -y -i ../p/y2.mp4 -vn -ac 2 -ar 48000 sting.wav; ffmpeg -v error -y -i ../p/y4.mp4 -vn -ac 2 -ar 48000 outro.wav
for X in A B C; do
 ffmpeg -v error -y -i mix8_${X}y.wav -t $T -af "afade=t=out:st=$(python3 -c "print(625/30-0.04)"):d=0.04" a1.wav
 ffmpeg -v error -y -ss $T -i mix8_${X}y.wav -af "afade=t=in:d=0.02" a3.wav
 ffmpeg -v error -y -i a1.wav -i sting.wav -i a3.wav -i outro.wav -filter_complex "[0:a][1:a][2:a][3:a]concat=n=4:v=0:a=1[a]" -map "[a]" aud_$X.wav
done
ffmpeg -v error -y -i vid7.mp4 -i aud_A.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart /home/user/motion_graphics/masters/Very_Upgrades_YouTube_v7_1440p_master.mp4
ffmpeg -v error -y -i vid7.mp4 -i aud_A.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 5.2M -maxrate 8M -bufsize 12M -c:a aac -b:a 256k -shortest -movflags +faststart /home/user/motion_graphics/Very_Upgrades_YouTube_v7_1440p.mp4
# music comparison: same 35 s (section start + first word reveal + quiz Q1 countdown)
for X in A B C; do
 ffmpeg -v error -y -ss 51.9 -t 22 -i vid7.mp4 -ss 51.9 -t 22 -i aud_$X.wav -ss 344 -t 14 -i vid7.mp4 -ss 344 -t 14 -i aud_$X.wav -filter_complex "[0:v]scale=1280:-2[a];[2:v]scale=1280:-2[b];[a][1:a][b][3:a]concat=n=2:v=1:a=1[v][o]" -map "[v]" -map "[o]" -c:v libx264 -crf 22 -preset fast -c:a aac -b:a 192k /home/user/motion_graphics/Music_Option_$X.mp4
done
echo FIN
