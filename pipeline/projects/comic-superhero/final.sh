set -e
ENC="-c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709"
read H1 H2 H3 <<< $(python3 -c "import json;print(*json.load(open('final_map.json'))['H'])")
N=11829
mkdir -p fin
part(){ # $1 name $2 start $3 end
 ffmpeg -v error -y -ss $(python3 -c "print($2/30)") -i base.mp4 -framerate 30 -start_number $2 -i fr/card/%05d.png -framerate 30 -start_number $2 -i fr/ov/%05d.png -filter_complex "[1]scale=1160:-1:flags=lanczos[c];[0][c]overlay=2620:300:format=auto[x];[x][2]overlay=format=auto,format=yuv420p" -frames:v $(($3-$2)) $ENC fin/$1.mp4; }
hold(){ # $1 name $2 frame
 ffmpeg -v error -y -ss $(python3 -c "print(($2-1)/30)") -i base.mp4 -frames:v 1 fin/$1.png
 ffmpeg -v error -y -loop 1 -framerate 30 -i fin/$1.png -framerate 30 -i holds/$1/card/%05d.png -framerate 30 -i holds/$1/ov/%05d.png -filter_complex "[0]gblur=sigma=36,eq=brightness=-0.08[b];[1]scale=1160:-1:flags=lanczos[c];[b][c]overlay=2620:300:format=auto[x];[x][2]overlay=format=auto,format=yuv420p" -frames:v 90 $ENC fin/$1.mp4; }
part p0 0 $H1; hold h1 $H1; part p1 $H1 $H2; hold h2 $H2; part p2 $H2 $H3; hold h3 $H3; part p3 $H3 $N
printf "file 'p0.mp4'\nfile 'h1.mp4'\nfile 'p1.mp4'\nfile 'h2.mp4'\nfile 'p2.mp4'\nfile 'h3.mp4'\nfile 'p3.mp4'\n" > fin/l.txt
ffmpeg -v error -y -f concat -safe 0 -i fin/l.txt -c copy fin/lesson_v.mp4
echo DONE
