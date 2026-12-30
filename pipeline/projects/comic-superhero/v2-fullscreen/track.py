"""Head position 4x a second: pinkish skin (not the orange sky / green glow) -> track.json {A:[[t,cx,foreheadtop,facew]...]} 4K px"""
import subprocess,numpy as np,json,cv2
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
def mask(f):
    f=f.astype(int);R,G,B=f[...,0],f[...,1],f[...,2]
    m=(R>105)&(R-G>14)&(R-G<80)&(R-B>12)&(R-B<100)&(G>65)&(B>55)
    return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
def det(f):
    m=mask(f);m[330:]=0;n,l,s,c=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)))
    best=None
    for i in range(1,n):
        x,y,w,h,a=s[i]
        if a<2500 or w<60 or not 200<c[i][0]<760 or y>230: continue
        if best is None or a>s[best][4]: best=i
    if best is None:return None
    q=l==best;rows=q.sum(1);ok=np.where(rows>38)[0]
    if not len(ok):return None
    y=ok[0];xs=np.where(q[y+5:y+70])[1];cx=int(np.median(xs));g=f.astype(int);col=g[:,max(0,cx-14):cx+14];bl=((col[...,2]>col[...,0]+28)&(col[...,2]>col[...,1]+8)).mean(1);z=np.where((bl[y+55:-6]>.6)&(bl[y+61:]>.6))[0];ch=(y+55+z[0])*4.0 if len(z) else -1.0
    return float(cx)*4,y*4.0,float(np.percentile(xs,97)-np.percentile(xs,3))*4,ch
def part(r):
    k,a,b=r;out=[];p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-ss',str(a),'-i',f'../dl/{k}.mp4','-t',str(b-a),'-an','-vf','fps=5,scale=960:540','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);i=0
    while True:
        d=p.stdout.read(960*540*3)
        if len(d)<960*540*3:break
        r=det(np.frombuffer(d,np.uint8).reshape(540,960,3))
        if r:out.append([a+i/5,*r])
        i+=1
    return k,out
if __name__=='__main__':
    J=[('A',a,min(a+12,232)) for a in range(46,232,12)]+[('B',a,min(a+12,187)) for a in range(2,155,12)]
    T={'A':[],'B':[]}
    with ProcessPoolExecutor(4) as ex:
        for k,o in ex.map(part,J):T[k]+=o
    json.dump(T,open('track.json','w'))
    for k in T:a=np.array(T[k]);print(k,len(a),*[np.percentile(a[:,c],[1,10,50,90,99]).round() for c in (1,2,3,4)])
