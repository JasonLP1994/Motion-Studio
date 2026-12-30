"""Head position every 0.5 s of the source, from skin colour against the black-and-white set -> track.json [[t,cx,hairtop]...] in 4K px"""
import subprocess,numpy as np,json
from concurrent.futures import ProcessPoolExecutor
def part(r):
    a,b=r;out=[];p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',str(a),'-i','../dl/src.mp4','-t',str(b-a),'-vf','fps=2,scale=960:540','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);i=0
    while True:
        d=p.stdout.read(960*540*3)
        if len(d)<960*540*3: break
        f=np.frombuffer(d,np.uint8).reshape(540,960,3).astype(int);R,G,B=f[...,0],f[...,1],f[...,2]
        m=(R>95)&(G>60)&(R-G>12)&(R-G<85)&(R-B>18);m[:,:110]=0;m[:,560:]=0;rows=m.sum(1);ok=np.where((rows[:-6]>32)&(rows[6:]>40))[0]
        if len(ok):
            y=ok[0];xs=np.where(m[y+8:y+60])[1];out.append([a+i/2,float(np.median(xs))*4,(y-41)*4.0])
        i+=1
    return out
if __name__=='__main__':
    n=16;R=[(round(1060/n*i)/2,round(1060/n*(i+1))/2) for i in range(n)]
    with ProcessPoolExecutor(4) as ex: o=sorted(sum(ex.map(part,R),[]))
    json.dump(o,open('track.json','w'));a=np.array(o);print(len(o),np.percentile(a[:,1],[1,10,50,90,99]),np.percentile(a[:,2],[1,10,50,90,99]))
    for t in (10,60,100,240,300,360,400,445,480,495): print(t,[q for q in o if q[0]==t])
