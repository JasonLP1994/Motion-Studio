import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
R='/tmp/claude-0/s/749570254930/scratchpad/v14/';P=R+'p2/'
D=json.load(open(R+'p/edl.json'));IT=D['items'];PL=json.load(open(P+'plan.json'));SH=PL['SHOTS']
os.makedirs(P+'b',exist_ok=True);os.makedirs(P+'br',exist_ok=True)
POST="hqdn3d=1.2:1.2:4:4,eq=contrast=1.04:saturation=1.06,unsharp=5:5:0.45,format=yuv420p"
def zexpr(z0,z1,T):return f"({z0}+({z1}-{z0})*(1-pow(1-min(t/{T:.3f},1),2)))"
jobs=[];cam=[]
for i,s in enumerate(PL['segs']):
    it=IT[s['item']];T=s['n']/30
    if s['shot']=='HOLD':
        z0,z1,ax,ay=1.0,1.06,0.45,0.30;start=it['a']-0.05  # freeze source frame
        inp=['-ss',f'{start:.4f}','-i',R+f"dl/r{it['src']}.mov",'-frames:v','1','-f','image2','-update','1',P+f'b/h{i}.png']
        subprocess.run(['ffmpeg','-v','error','-y']+inp,check=True)
        src=['-loop','1','-i',P+f'b/h{i}.png']
    else:
        z0,z1,ax,ay=SH[s['shot']];src=['-ss',f"{it['a']+s['off']/30:.4f}",'-i',R+f"dl/r{it['src']}.mov"]
    Z=zexpr(z0,z1,T)
    vf=f"scale=w='trunc(2560*{Z}/2)*2':h=-2:eval=frame:flags=lanczos,crop=2560:1440:x='{ax}*(iw-2560)':y='{ay}*(ih-1440)',{POST}"
    jobs.append(['ffmpeg','-v','error','-y']+src+['-frames:v',str(s['n']),'-an','-vf',vf,'-r','30','-c:v','libx264','-preset','veryfast','-crf','13',P+f'b/{i:03d}.mp4'])
    cam.append(dict(o=s['o'],n=s['n'],z0=z0,z1=z1,ax=ax,ay=ay))
json.dump(cam,open(P+'cam.json','w'))
for j,b in enumerate(PL['brolls']):
    n=round((b['b']-b['a'])*30)
    vf=f"scale=w='trunc(2560*{zexpr(1.0,1.07,n/30)}/2)*2':h=-2:eval=frame:flags=lanczos,crop=2560:1440:x='0.5*(iw-2560)':y='0.5*(ih-1440)',unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.05,format=yuv420p"
    jobs.append(['ffmpeg','-v','error','-y','-ss',str(b['cin']),'-i',f"/tmp/claude-0/s/749570254930/scratchpad/broll/{b['clip']}.mp4",'-frames:v',str(n),'-an','-vf',vf,'-r','30','-c:v','libx264','-preset','veryfast','-crf','14',P+f'br/{j:02d}.mp4'])
def run(c):
    r=subprocess.run(c,capture_output=True,text=True);return c[-1],r.returncode,r.stderr[-300:]
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(run,jobs):
        if x[1]: print(x)
open(P+'b/l.txt','w').write(''.join(f"file {i:03d}.mp4\n" for i in range(len(PL['segs']))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',P+'b/l.txt','-c','copy',P+'base.mp4'],check=True)
r=subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',P+'base.mp4'],capture_output=True,text=True);print(r.stdout.strip(),D['NF'])
for j in range(len(PL['brolls'])):
    r=subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',P+f'br/{j:02d}.mp4'],capture_output=True,text=True);print('br',j,r.stdout.strip(),round((PL['brolls'][j]['b']-PL['brolls'][j]['a'])*30))
