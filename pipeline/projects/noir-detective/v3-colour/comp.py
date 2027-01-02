import cv2,numpy as np,json,sys,subprocess
W,H=3840,2160;AX,AY=0.55,0.42
Z=json.load(open('zoom.json'));D=json.loads(open('g/data.js').read()[12:].rstrip().rstrip(';'));SC=D['SC']
def scn(f):
    t=f/30;return 0 if t<SC[0] else 1 if t<SC[1] else 2 if t<SC[2] else 3 if t<SC[3] else 4
PL={}
def plate(s,z):
    if (s,z) not in PL:
        p=cv2.resize(cv2.imread(f'w/plate{s}.png'),(W,H),interpolation=cv2.INTER_CUBIC)
        if z!=1.0:
            cw,ch=int(W/z)//2*2,int(H/z)//2*2;x0=int(W*AX-W*AX/z);y0=int(H*AY-H*AY/z);p=cv2.resize(p[y0:y0+ch,x0:x0+cw],(W,H),interpolation=cv2.INTER_CUBIC)
        PL[(s,z)]=cv2.GaussianBlur(p,(5,5),0)
    return PL[(s,z)]
def bgmask(reg,pl):
    rb=cv2.GaussianBlur(reg,(5,5),0).astype(np.int16);d=np.abs(rb-pl.astype(np.int16)).sum(2)
    m=(d<55).astype(np.uint8)*255;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
    # thin background detail is not a hand: keep only solid shapes in front of the card
    fg=cv2.morphologyEx(255-m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)));m=255-fg
    return cv2.GaussianBlur(m,(5,5),0).astype(np.float32)/255
def xf(q,z):
    q=np.float32(q)
    if z==1.0: return q
    cw=int(W/z)//2*2;x0=int(W*AX-W*AX/z);y0=int(H*AY-H*AY/z);return (q-np.float32([x0,y0]))*(W/cw)
PAPERS=[(1444,606,2012,1454),(2126,606,2698,1452),(2808,610,3380,1452)]
PANEL={1:(1800,470,1.0,-1.2),2:(1960,660,0.86,1.0),3:(1990,640,0.86,-1.0)}
def desat(fr):
    f=fr.astype(np.float32);g=(f[...,0]*0.114+f[...,1]*0.587+f[...,2]*0.299)[...,None]
    return np.clip(g+0.32*(f-g),0,255).astype(np.uint8)
def warp_into(fr,src,q,s,z,mode):
    qq=xf(q,z);x0,y0=np.floor(qq.min(0)).astype(int);x1,y1=np.ceil(qq.max(0)).astype(int);x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
    h,w=src.shape[:2];M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),qq-np.float32([x0,y0]))
    wi=cv2.warpPerspective(src,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    a=wi[...,3].astype(np.float32)/255;reg=fr[y0:y1,x0:x1];bm=bgmask(reg,plate(s,z)[y0:y1,x0:x1]);cols=np.arange(x0,x1)[None,:];bm=np.where(cols>=2450,1.0,bm);a*=bm;a=a[...,None]
    col=wi[...,:3].astype(np.float32)
    if mode=='mul': out=reg*(1-a)+(reg.astype(np.float32)*col/255)*a
    else: out=reg*(1-a)+col*a
    fr[y0:y1,x0:x1]=out.astype(np.uint8)
def graphics(fr,f,at):
    s=scn(f);z=Z[f]
    if at is None: return fr
    if s in (0,4):
        for i,(x0,y0,x1,y1) in enumerate(PAPERS):
            ink=at[0:846,2000+i*610:2000+i*610+570]
            # composite ink over white for multiply
            al=ink[...,3:4].astype(np.float32)/255;col=(255*(1-al)+ink[...,:3]*al).astype(np.uint8)
            src=np.dstack([col,np.full(col.shape[:2],255,np.uint8)])
            warp_into(fr,src,[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],s,z,'mul')
    elif s in PANEL:
        pan=at[0:1400,0:1960]
        if pan[...,3].max()>0:
            px,py,sc,rot=PANEL[s];w,h=1960*sc,1400*sc
            c=np.float32([px+w/2,py+h/2]);r=np.deg2rad(rot)
            pts=np.float32([[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]]);R=np.float32([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]])
            q=pts@R.T+c;warp_into(fr,pan,q,s,z,'over')
    return fr
if __name__=='__main__' and sys.argv[1]=='test':
    for t in sys.argv[2:]:
        f=round(float(t)*30);subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{f/30:.4f}','-i','base.mp4','-frames:v','1','tmpb.png']);fr=desat(cv2.imread('tmpb.png'))
        at=cv2.imread(f'tst/at/{f:05d}.png',cv2.IMREAD_UNCHANGED);fr=graphics(fr,f,at)
        ov=cv2.imread(f'tst/ov/{f:05d}.png',cv2.IMREAD_UNCHANGED);al=ov[...,3:4].astype(np.float32)/255;fr=(fr*(1-al)+ov[...,:3]*al).astype(np.uint8)
        cv2.imwrite(f'cmp_{float(t):.2f}.jpg',cv2.resize(fr,(1280,720)),[cv2.IMWRITE_JPEG_QUALITY,85])
