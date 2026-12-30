"""Full-screen vertical base: 1080x1660 crop of each take (placed at y=260), gentle per-shot zoom, zoom kept across holds."""
import json,subprocess
from concurrent.futures import ThreadPoolExecutor
R='/tmp/claude-0/s/749570254930/scratchpad/v14/';IT=json.load(open(R+'p/edl.json'))['items'];SG=json.load(open(R+'p2/plan.json'))['segs']
CX={1:.445,2:.452,3:.447,4:.488};Z={'W':(1.0,1.03),'M':(1.06,1.07),'C':(1.12,1.13),'ZI':(1.0,1.08),'ZO':(1.08,1.0),'MR':(1.05,1.06),'HOLD':(1.0,1.05)}
jobs=[]
for i,s in enumerate(SG):
    it=IT[s['item']];T=s['n']/30;z0,z1=Z[s['shot']];cx=CX[it['src']]
    if s['shot']=='HOLD':
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f"{it['a']-0.05:.4f}",'-i',R+f"dl/r{it['src']}.mov",'-frames:v','1','-update','1',f'b/h{i}.png'],check=True);src=['-loop','1','-i',f'b/h{i}.png']
    else: src=['-ss',f"{it['a']+s['off']/30:.4f}",'-i',R+f"dl/r{it['src']}.mov"]
    e=f"({z0}+({z1}-{z0})*(1-pow(1-min(t/{T:.3f},1),2)))"
    vf=f"scale=w='trunc(2951.1*{e}/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1660:x='{cx}*iw-540':y='0.15*(ih-1660)',hqdn3d=1:1:4:4,eq=contrast=1.04:saturation=1.06,unsharp=5:5:0.4,format=yuv420p"
    jobs.append(['ffmpeg','-v','error','-y','-threads','2']+src+['-frames:v',str(s['n']),'-an','-vf',vf,'-r','30','-c:v','libx264','-preset','veryfast','-crf','14',f'b/{i:03d}.mp4'])
def run(c):
    r=subprocess.run(c,capture_output=True,text=True);return c[-1],r.returncode,r.stderr[-200:]
with ThreadPoolExecutor(4) as ex:
    for x in ex.map(run,jobs):
        if x[1]: print(x)
open('b/l.txt','w').write(''.join(f'file {i:03d}.mp4\n' for i in range(len(SG))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','b/l.txt','-c','copy','base.mp4'],check=True)
print('frames',subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0','base.mp4'],capture_output=True,text=True).stdout.strip())
