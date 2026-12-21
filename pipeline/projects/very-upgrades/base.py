import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
R='/tmp/claude-0/s/749570254930/scratchpad/v14/'
D=json.load(open(R+'p/edl.json'));IT=D['items']
os.makedirs(R+'p/b',exist_ok=True)
AX,AY=0.45,0.30;z=1.0;jobs=[];zs=[];prev=None
VF="hqdn3d=1.5:1.5:5:5,scale=2560:1440:flags=lanczos,eq=contrast=1.04:saturation=1.06,unsharp=5:5:0.5,format=yuv420p"
for i,it in enumerate(IT):
    if 'hold' in it:
        zs.append(zs[-1]);continue
    if i and not ('hold' in IT[i-1]): z=1.08 if z==1.0 else 1.0
    zs.append(z);w=int(3840/z)//2*2;h=int(2160/z)//2*2;x0=int(AX*(3840-w));y0=int(AY*(2160-h))
    jobs.append(['ffmpeg','-v','error','-y','-ss',f"{it['a']:.4f}",'-i',R+f"dl/r{it['src']}.mov",'-frames:v',str(it['n']),'-an','-vf',f"crop={w}:{h}:{x0}:{y0},{VF}",'-r','30','-c:v','libx264','-preset','veryfast','-crf','13',R+f'p/b/{i:03d}.mp4'])
json.dump(zs,open(R+'p/zooms.json','w'))
def run(c):
    r=subprocess.run(c,capture_output=True,text=True);return c[-1],r.returncode,r.stderr[-300:]
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(run,jobs):
        if x[1]: print(x)
# holds: freeze last frame of previous item
for i,it in enumerate(IT):
    if 'hold' not in it: continue
    p=R+f'p/b/{i-1:03d}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-sseof','-0.1','-i',p,'-frames:v','1','-update','1',R+f'p/b/h{i}.png'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-i',R+f'p/b/h{i}.png','-frames:v',str(it['n']),'-r','30','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',R+f'p/b/{i:03d}.mp4'],check=True)
open(R+'p/b/l.txt','w').write(''.join(f"file {i:03d}.mp4\n" for i in range(len(IT))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',R+'p/b/l.txt','-c','copy',R+'p/base.mp4'],check=True)
r=subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',R+'p/base.mp4'],capture_output=True,text=True);print(r.stdout.strip(),D['NF'])
