import cv2,numpy as np,json,sys,subprocess
W,H=3840,2160;AX,AY=0.55,0.42
Z=json.load(open('zoom.json'));D=json.loads(open('g/data.js').read()[12:].rstrip().rstrip(';'));SC=D['SC']
def scn(f):
    t=f/30;return 0 if t<SC[0] else 1 if t<SC[1] else 2 if t<SC[2] else 3
R=lambda x0,y0,x1,y1:[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]
SCR={1:[('wall',(0,0,1380,1300),R(250,90,940,740),'white')],
     2:[('L',(0,0,1060,400),R(113,253,467,386),'dark'),('R',(0,420,1030,460),R(1463,233,1807,387),'dark')],
     3:[('C',(0,0,1420,806),R(514,249,1224,652),'dark'),('L',(1440,0,570,680),[[14,268],[298,326],[298,585],[14,607]],'dark'),('R',(2030,0,570,680),[[1630,327],[1908,266],[1908,607],[1630,585]],'dark')]}
def xf(q,z):
    q=np.float32(q)*2
    if z==1.0: return q
    cw=int(W/z)//2*2;x0=int(W*AX-W*AX/z);y0=int(H*AY-H*AY/z);return (q-np.float32([x0,y0]))*(W/cw)
PL={}
def plate(s,z):
    if (s,z) not in PL:
        p=cv2.resize(cv2.imread(f'w/plate{s}.png'),(W,H),interpolation=cv2.INTER_CUBIC)
        if z!=1.0:
            cw,ch=int(W/z)//2*2,int(H/z)//2*2;x0=int(W*AX-W*AX/z);y0=int(H*AY-H*AY/z);p=cv2.resize(p[y0:y0+ch,x0:x0+cw],(W,H),interpolation=cv2.INTER_CUBIC)
        PL[(s,z)]=cv2.GaussianBlur(p,(5,5),0)
    return PL[(s,z)]
def keyp(reg,pl,kind):
    rb=cv2.GaussianBlur(reg,(5,5),0).astype(np.int16);d=np.abs(rb-pl.astype(np.int16)).sum(2)
    r=pl[...,2].astype(np.int16);g=pl[...,1].astype(np.int16);b=pl[...,0].astype(np.int16);lum=.299*r+.587*g+.114*b
    mx=np.maximum(np.maximum(r,g),b);mn=np.minimum(np.minimum(r,g),b)
    like=((lum>185)&(mx-mn<35)) if kind=='white' else ((lum<140)&(mx-mn<45))
    m=((d<70)&like).astype(np.uint8)*255
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    return m
def key(reg,kind):
    r=reg[...,2].astype(np.int16);g=reg[...,1].astype(np.int16);b=reg[...,0].astype(np.int16)
    lum=.299*r+.587*g+.114*b;mx=np.maximum(np.maximum(r,g),b);mn=np.minimum(np.minimum(r,g),b)
    m=((lum>200)&(mx-mn<30)) if kind=='white' else ((lum<50)&(mx-mn<35))
    m=m.astype(np.uint8)*255;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    return m
def screens(fr,f,atlas):
    s=scn(f)
    if s==0 or atlas is None: return fr
    for name,(ax,ay,aw,ah),q,kind in SCR[s]:
        src=atlas[ay:ay+ah,ax:ax+aw]
        qq=xf(q,Z[f]);x0,y0=np.floor(qq.min(0)).astype(int);x1,y1=np.ceil(qq.max(0)).astype(int);x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
        if x1-x0<10 or y1-y0<10: continue
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[aw,0],[aw,ah],[0,ah]]),qq-np.float32([x0,y0]))
        wimg=cv2.warpPerspective(src,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
        reg=fr[y0:y1,x0:x1];a=keyp(reg,plate(s,Z[f])[y0:y1,x0:x1],kind).astype(np.float32)/255
        poly=np.zeros(a.shape,np.uint8);cv2.fillPoly(poly,[np.int32(np.round(qq-np.float32([x0,y0])))],255);a*=poly.astype(np.float32)/255
        if wimg.shape[2]==4: a*=wimg[...,3].astype(np.float32)/255
        a=cv2.GaussianBlur(a,(3,3),0)[...,None];fr[y0:y1,x0:x1]=(reg*(1-a)+wimg[...,:3]*a).astype(np.uint8)
    return fr
if __name__=='__main__' and sys.argv[1]=='test':
    for t in sys.argv[2:]:
        f=round(float(t)*30);subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{f/30:.4f}','-i','base.mp4','-frames:v','1','tmpb.png']);fr=cv2.imread('tmpb.png')
        at=cv2.imread(f'tst/at/{f:05d}.png',cv2.IMREAD_UNCHANGED);fr=screens(fr,f,at)
        ov=cv2.imread(f'tst/ov/{f:05d}.png',cv2.IMREAD_UNCHANGED);al=ov[...,3:4].astype(np.float32)/255;fr=(fr*(1-al)+ov[...,:3]*al).astype(np.uint8)
        cv2.imwrite(f'cmp_{float(t):.2f}.jpg',cv2.resize(fr,(1280,720)),[cv2.IMWRITE_JPEG_QUALITY,85])
