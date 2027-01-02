"""Colour version. python3 final.py A B out : lesson frames [A,B) of base.mp4; the 5 s thinking hold sits before frame H."""
import cv2,numpy as np,json,subprocess,sys
from comp import graphics
cv2.setNumThreads(1);A,B,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
FM=json.load(open('final_map.json'));H=FM['H'][0];HL=FM['HL'];FS=3840*2160*3
dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,A-.5)/30:.5f}','-i','base.mp4','-frames:v',str(B-A),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','3840x2160','-r','30','-i','-','-vf','noise=alls=4:allf=t,vignette=PI/6,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','fast','-crf','15','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
def box(p):
    o=cv2.imread(p,-1);ys=np.where(o[...,3].max(1)>0)[0];xs=np.where(o[...,3].max(0)>0)[0]
    if len(ys)==0: return None
    y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1;r=o[y0:y1,x0:x1];al=r[...,3:4].astype(np.float32)/255;return y0,y1,x0,x1,1-al,r[...,:3]*al
import os
C={}
def over(fr,p):
    k=os.path.realpath(p)
    if C.get('k')!=k: C['k']=k;C['v']=box(p)
    if C['v'] is not None:
        y0,y1,x0,x1,ia,c=C['v'];fr[y0:y1,x0:x1]=(fr[y0:y1,x0:x1]*ia+c).astype(np.uint8)
    return fr
ak=None;last=None;n=0
for i in range(A,B):
    b=dec.stdout.read(FS);assert len(b)==FS,('short',i)
    p=f'fr/at/{i:05d}.png';k=os.path.realpath(p)
    if k!=ak: ak=k;at=cv2.imread(p,-1)
    fr=graphics(np.frombuffer(b,np.uint8).reshape(2160,3840,3).copy(),i,at)
    if i==H:
        assert last is not None
        for j in range(HL): enc.stdin.write(over(last.copy(),f'holdfr/ov/h{j:04d}.png').tobytes());n+=1
    last=fr.copy() if H-2<=i<=H else None
    enc.stdin.write(over(fr,f'fr/ov/{i:05d}.png').tobytes());n+=1
enc.stdin.close();assert enc.wait()==0;print('ok',out,n,flush=True)
