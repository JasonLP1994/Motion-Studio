import json,subprocess,wave,numpy as np,os
from concurrent.futures import ThreadPoolExecutor
segs=json.load(open('w/segs.json'));os.makedirs('b',exist_ok=True)
W,H,Z=3840,2160,1.1
zs=[];z=False;since=0;prev=None;o=0
for i,(k,a,b) in enumerate(segs):
    if i==0 or k!=prev or (i>0 and segs[i-1][0]==k and False): z=False;since=o
    else:
        removed=(a-segs[i-1][2])/30
        if removed>=1.0 or (o-since)/30>=4.0: z=not z;since=o
    # new scene: first seg of B, or after scene cuts (big removals >2.5s) -> 100%
    if i>0 and segs[i-1][0]==k and (a-segs[i-1][2])/30>2.5: z=False;since=o
    zs.append(Z if z else 1.0);prev=k;o+=b-a
def vf(zz):
    c=''
    if zz!=1.0:
        cw,ch=int(W/zz)//2*2,int(H/zz)//2*2;x=int(W*0.52-cw/2);y=int(H*0.30-H*0.30/zz)
        c=f'crop={cw}:{ch}:{x}:{y},scale={W}:{H}:flags=lanczos,'
    return 'hqdn3d=1.2:1.2:5:5,'+c+'eq=contrast=1.03:saturation=1.06,unsharp=5:5:0.35:5:5:0,format=yuv420p'
def enc(j):
    i,(k,a,b)=j
    if os.path.exists(f'b/{i:02d}.mp4'): return
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a/30:.4f}','-i',f'dl/{k}.mp4','-an','-frames:v',str(b-a),'-vf',vf(zs[i]),'-c:v','libx264','-preset','veryfast','-crf','12','-r','30','-g','30',f'b/{i:02d}.mp4'],check=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(enc,enumerate(segs)))
open('b/l.txt','w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(segs))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','b/l.txt','-c','copy','base.mp4'],check=True)
aud=[];f=int(.008*48000);r=np.linspace(0,1,f)
X={k:np.frombuffer(wave.open(f'w/{k}48.wav').readframes(10**9),np.int16).astype(np.float32) for k in 'AB'}
for k,a,b in segs:
    s=int(round(a/30*48000));n=(b-a)*1600;g=X[k][s:s+n].copy()
    if len(g)<n: g=np.pad(g,(0,n-len(g)))
    g[:f]*=r;g[-f:]*=r[::-1];aud.append(g)
y=np.concatenate(aud).clip(-32768,32767).astype(np.int16)
o=wave.open('voice_raw.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(48000);o.writeframes(y.tobytes());o.close()
fz=[];[fz.extend([zs[i]]*(b-a)) for i,(k,a,b) in enumerate(segs)]
json.dump(fz,open('zoom.json','w'));print(len(fz),len(y)/48000,zs)
