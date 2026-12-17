import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
R='/tmp/claude-0/s/749570254930/scratchpad/v13/'
D=json.load(open(R+'p/edl.json'));S=D['segs']
os.makedirs(R+'p/b',exist_ok=True)
AX,AY=0.40,0.36;jobs=[];z=1.0;zs=[]
for i,s in enumerate(S):
    if i: z=1.08 if z==1.0 else 1.0
    zs.append(z);w=int(1920/z)//2*2;h=int(1080/z)//2*2;x0=int(AX*(1920-w));y0=int(AY*(1080-h))
    vf=(f"crop={w}:{h}:{x0}:{y0},hqdn3d=1.2:1.2:4:4,scale=2560:1440:flags=lanczos,"
        "curves=all='0/0 0.5/0.47 0.85/0.81 1/0.95',eq=contrast=1.06:saturation=1.10,colorbalance=rm=.02:bm=-.025:bh=-.02,unsharp=5:5:0.45,format=yuv420p")
    jobs.append(['ffmpeg','-v','error','-y','-ss',f"{s['a']:.4f}",'-i',R+'dl/video.mp4','-frames:v',str(s['n']),'-an','-vf',vf,'-r','30','-c:v','libx264','-preset','veryfast','-crf','12',R+f'p/b/{i:03d}.mp4'])
json.dump(zs,open(R+'p/zooms.json','w'))
def run(c):
    r=subprocess.run(c,capture_output=True,text=True);return c[-1][-8:],r.returncode,r.stderr[-200:]
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(run,jobs):
        if x[1]: print(x)
open(R+'p/b/l.txt','w').write(''.join(f"file {i:03d}.mp4\n" for i in range(len(S))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',R+'p/b/l.txt','-c','copy',R+'p/base.mp4'],check=True)
r=subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',R+'p/base.mp4'],capture_output=True,text=True);print(r.stdout,D['NF'])
