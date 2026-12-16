import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
R='/tmp/claude-0/s/749570254930/scratchpad/v12/';FPS=30
D=json.load(open(R+'p/edl.json'));IV=D['iv'];NF=D['NF']
C={k:R+f'dl/{k}.mp4' for k in ['c01_131651','c02_131733','c03_131808','c04_131822','c05_131843','c06_131907','c07_132017','c08_132043','c09_132103','vo1_131513','vo2_131555']}
c=lambda n:[k for k in C if k.startswith(n)][0]
# (out_start, kind, clip, clip_t, cx)
S=[(0,'face','vo1',0,0),(2.50,'f','c02',0.3,.42),(7.07,'f','c01',11.6,.55),(9.83,'f','c01',24.9,.6),(13.13,'f','c05',0.8,.6),
 (16.23,'f','c03',0.8,.68),(17.2,'f','c06',3.0,.66),(19.5,'f','c07',3.9,.5),(21.6,'f','c08',0.3,.52),(23.65,'f','c08',7.2,.56),(26.3,'f','c08',12.3,.55),
 (27.6,'f','c09',0.2,.56),(32.25,'f','c01',13.0,.55),(33.15,'f','c01',29.2,.5),(34.07,'f','c06',4.0,.66),(34.9,'f','c07',5.2,.5),(35.75,'f','c08',8.6,.56),(37.37,'face','vo2',0,0)]
fr=[round(s[0]*FPS) for s in S]+[NF]
jobs=[]
m=Image.new('L',(960,1080),0);ImageDraw.Draw(m).rounded_rectangle([0,0,959,1079],44,fill=255);m.save(R+'p/mask.png')
os.makedirs(R+'p/sh',exist_ok=True)
TM="zscale=t=linear:npl=400,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.4:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
GR="eq=saturation=1.14:contrast=1.04,colorbalance=rm=.03:gm=.005:bm=-.035:rh=.015:bh=-.01"
for i,(t,k,cl,ct,cx) in enumerate(S):
    f0,f1=fr[i],fr[i+1];n=f1-f0
    if k=='f':
        W=1215;x0=int(min(3840-W,max(0,cx*3840-W/2)))
        cmd=['ffmpeg','-v','error','-y','-ss',str(ct),'-i',C[c(cl)],'-frames:v',str(n),'-an','-vf',f"{TM},crop={W}:2160:{x0}:0,scale=1080:1920:flags=lanczos,{GR},fps=30",'-c:v','libx264','-preset','veryfast','-crf','10','-pix_fmt','yuv420p',R+f'p/sh/{i:02d}.mp4']
        jobs.append(cmd)
    else:
        # face synced through edl intervals between f0,f1
        segs=[]
        for o in IV:
            of0=round(o['o']*FPS);of1=of0+o['n']
            a0=max(of0,f0);a1=min(of1,f1)
            if a1>a0 and o['src']==cl: segs.append((o['a']+(a0-of0)/FPS,a1-a0))
        parts=[]
        for j,(st,nn) in enumerate(segs):
            p=R+f'p/sh/{i:02d}_{j}.mp4';parts.append(p)
            fc=(f"[0:v]fps=30,scale=in_range=full:out_range=tv,setsar=1,split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=40:2,eq=brightness=-0.10:saturation=0.8[bg];"
                f"[b]crop=640:720:217:0,scale=960:1080:flags=lanczos,eq=saturation=1.05,colorbalance=rm=.02:bm=-.02,format=yuva420p[fg];[fg][1:v]alphamerge[fm];[bg][fm]overlay=60:300,format=yuv420p")
            jobs.append(['ffmpeg','-v','error','-y','-ss',f'{st:.3f}','-i',C[c(cl)],'-loop','1','-i',R+'p/mask.png','-filter_complex',fc,'-frames:v',str(nn),'-an','-c:v','libx264','-preset','veryfast','-crf','10','-pix_fmt','yuv420p',p])
        S[i]=S[i]+(parts,)
json.dump(dict(S=S,fr=fr),open(R+'p/shots.json','w'))
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True);e=[l for l in r.stderr.splitlines() if 'RPU' not in l and 'repeated' not in l]
    return cmd[-1],r.returncode,e[:3]
with ThreadPoolExecutor(3) as ex:
    for res in ex.map(run,jobs): print(res,flush=True)
