"""head centre (fraction of width) every 0.5 s from skin pixels in the face band, smoothed"""
import subprocess,numpy as np,json,cv2
from concurrent.futures import ThreadPoolExecutor
def go(f):
    raw=subprocess.run(['ffmpeg','-v','error','-threads','1','-skip_frame','nokey','-i',f'src/s{f}.mp4','-vf','fps=2,scale=480:270','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.uint8).reshape(-1,270,480,3).astype(int);o=[];p=None
    for fr in x:
        r,g,b=fr[80:180,120:300,0],fr[80:180,120:300,1],fr[80:180,120:300,2];m=(r>150)&(g>115)&(b>105)&(r-g>5)&(r-g<70)&(r-b<85)&(abs(g-b)<40);c=m.sum(0);q=np.where(c>25)[0]
        v=(120+(np.median(np.repeat(np.arange(180),c)) if c.sum()>300 else np.nan))/480;p=v if v==v else p;o.append(p)
    o=[next(v for v in o if v) if v is None else v for v in o];o=np.array(o,float);k=7;pad=np.pad(o,k//2,'edge');md=np.array([np.median(pad[i:i+k]) for i in range(len(o))]);pad=np.pad(md,3,'edge');return f,[float(v) for v in np.convolve(pad,np.ones(7)/7,'valid')]
with ThreadPoolExecutor(1) as ex:T=dict(ex.map(go,'4321'))
json.dump(T,open('track.json','w'))
for f in T:print(f,len(T[f]),round(min(T[f]),3),round(float(np.median(T[f])),3),round(max(T[f]),3))
