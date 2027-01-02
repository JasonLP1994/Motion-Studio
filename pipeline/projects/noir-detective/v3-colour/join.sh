cd /tmp/claude-0/s/749570254930/scratchpad/v18; set -e; O=/home/user/motion_graphics; OLD=$O/masters/Detective_ED_Endings_YouTube_4K.mp4; M=$O/masters/Detective_ED_Endings_YouTube_Colour_4K.mp4
while ! grep -q ALLDONE run.log; do sleep 3; done
ln -sf ../../v17/r/y_s.mp4 r/y_s.mp4; ln -sf ../../v17/r/y_o.mp4 r/y_o.mp4
(echo "file p00.mp4"; echo "file y_s.mp4"; ls r/p*.mp4 | sed 's#r/#file #' | tail -n +2; echo "file y_o.mp4") > r/cat.txt
ffmpeg -v error -y -f concat -safe 0 -i r/cat.txt -i $OLD -map 0:v -map 1:a -c copy -movflags +faststart $M
ffmpeg -v error -y -i $M -vf scale=2560:1440:flags=lanczos -c:v libx264 -preset medium -b:v 6.8M -maxrate 11M -bufsize 18M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart $O/Detective_ED_Endings_YouTube_Colour_1440p.mp4
for f in $M $O/Detective_ED_Endings_YouTube_Colour_1440p.mp4; do ls -la $f; ffprobe -v error -show_entries stream=codec_type,width,nb_frames,duration -of csv=p=0 $f; done; echo JOINED
