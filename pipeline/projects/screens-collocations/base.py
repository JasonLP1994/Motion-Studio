import json,subprocess,wave,numpy as np,os
from concurrent.futures import ThreadPoolExecutor
K=json.load(open('w/segs.json'));os.makedirs('b',exist_ok=True)
W,H,Z=3840,2160,1.07;AX,AY=0.55,0.42
zs=[];z=False;since=0;o=0
for i,(a,b) in enumerate(K):
    if i>0:
        rem=(a-K[i-1][1])/30
        if rem>2.5: z=False;since=o
        elif rem>=1.0 or (o-since)/30>=4.0: z=not z;since=o
    zs.append(Z if z else 1.0);o+=b-a
def crop(zz):
    cw,ch=int(W/zz)//2*2,int(H/zz)//2*2;x=int(W*AX-W*AX/zz);y=int(H*AY-H*AY/zz);return cw,ch,x,y
def vf(zz):
    c=''
    if zz!=1.0: cw,ch,x,y=crop(zz);c=f'crop={cw}:{ch}:{x}:{y},scale={W}:{H}:flags=lanczos,'
    return 'hqdn3d=1.2:1.2:5:5,'+c+'eq=contrast=1.03:saturation=1.05,unsharp=5:5:0.35:5:5:0,format=yuv420p'
def enc(j):
    i,(a,b)=j
    if os.path.exists(f'b/{i:02d}.mp4'): return
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a/30:.4f}','-i','dl/src.mp4','-an','-frames:v',str(b-a),'-vf',vf(zs[i]),'-c:v','libx264','-preset','veryfast','-crf','12','-r','30','-g','30',f'b/{i:02d}.tmp.mp4'],check=True)
    os.rename(f'b/{i:02d}.tmp.mp4',f'b/{i:02d}.mp4')
with ThreadPoolExecutor(2) as ex: list(ex.map(enc,enumerate(K)))
open('b/l.txt','w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(K))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','b/l.txt','-c','copy','base.mp4'],check=True)
x=np.frombuffer(wave.open('w/a48.wav').readframes(10**9),np.int16).astype(np.float32)
f=int(.008*48000);r=np.linspace(0,1,f);aud=[]
for a,b in K:
    s=int(round(a/30*48000));n=(b-a)*1600;g=x[s:s+n].copy()
    if len(g)<n: g=np.pad(g,(0,n-len(g)))
    g[:f]*=r;g[-f:]*=r[::-1];aud.append(g)
y=np.concatenate(aud).clip(-32768,32767).astype(np.int16)
o=wave.open('voice_raw.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(48000);o.writeframes(y.tobytes());o.close()
fz=[];[fz.extend([zs[i]]*(b-a)) for i,(a,b) in enumerate(K)]
json.dump(fz,open('zoom.json','w'));print('DONE',len(fz),len(y)/48000)
