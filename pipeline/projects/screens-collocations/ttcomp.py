import cv2,numpy as np,json,subprocess,sys
from comp import screens
T=json.load(open('tt.json'));HX=json.load(open('headx.json'));FM=json.load(open('final_map.json'));H=FM['H'];HL=FM['HL']
D=json.loads(open('g/data.js').read()[12:].rstrip().rstrip(';'));SC=D['SC']
k=sys.argv[1];c=[x for x in T if x['k']==k][0];A,B=c['a'],c['b']
bg=np.zeros((1920,1080,3),np.uint8);bg[:]=(33,29,27)
yy,xx=np.mgrid[0:1920,0:1080];stripe=((xx+yy)//60)%2==0;bg[(yy<120)&stripe]=(26,122,255)
def scn(f):
    t=f/30;return 0 if t<SC[0] else 1 if t<SC[1] else 2 if t<SC[2] else 3
cw=1900;ch=int(cw*920/1080)
def vid(fr,i):
    x0=int(min(3840-cw,max(0,HX[i]-cw/2)));return cv2.resize(fr[250:250+ch,x0:x0+cw],(1080,920),interpolation=cv2.INTER_AREA)
def blend(dst,png,x,y):
    h,w=png.shape[:2];al=png[...,3:4].astype(np.float32)/255;r=dst[y:y+h,x:x+w,:3];dst[y:y+h,x:x+w,:3]=(r*(1-al)+png[...,:3]*al).astype(np.uint8)
    if dst.shape[2]==4: dst[y:y+h,x:x+w,3]=np.maximum(dst[y:y+h,x:x+w,3],png[...,3])
def fit(img,mw,mh):
    s=min(mw/img.shape[1],mh/img.shape[0]);return cv2.resize(img,(int(img.shape[1]*s),int(img.shape[0]*s)),interpolation=cv2.INTER_AREA)
def panel(s,at,ov):
    P=np.zeros((720,1000,4),np.uint8)
    if s==0:
        src=ov[180:1600,80:1520];bgc=None
    elif s==1:
        src=at;bgc=(246,246,244)
    elif s==2:
        src=np.zeros((880,1060,4),np.uint8);src[0:400,0:1060]=at[0:400,0:1060];src[420:880,0:1030]=at[420:880,0:1030];bgc=(16,13,10)
    else:
        src=at[0:806,0:1420];bgc=(21,18,16)
    if bgc is not None:
        cv2.rectangle(P,(0,0),(999,719),(*bgc,255),-1);cv2.rectangle(P,(0,0),(999,719),(26,122,255,255),8)
    f=fit(src,960,680);blend(P,f,(1000-f.shape[1])//2,(720-f.shape[0])//2) if f.shape[2]==4 else None
    return P
def frame(v,P,cap):
    out=bg.copy();out[1000:1920]=v;blend(out,P,40,140)
    if cap is not None: blend(out,cap,0,0)
    return out
dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{A/30:.4f}','-i','base.mp4','-frames:v',str(B-A),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'tt/v{k}.mp4'],stdin=subprocess.PIPE)
last=lastP=None
for i in range(A,B):
    b=dec.stdout.read(3840*2160*3);fr=np.frombuffer(b,np.uint8).reshape(2160,3840,3).copy()
    s=scn(i);at=cv2.imread(f'fr/at/{i:05d}.png',cv2.IMREAD_UNCHANGED) if s else None
    ov=cv2.imread(f'fr/ov/{i:05d}.png',cv2.IMREAD_UNCHANGED) if s==0 else None
    fr=screens(fr,i,at) if s else fr
    if i in H:
        hat=cv2.imread('holdfr/at/h0000.png',cv2.IMREAD_UNCHANGED);HP=panel(3,hat,None)
        for j in range(HL):
            ho=cv2.imread(f'holdfr/ov/h{j:04d}.png',cv2.IMREAD_UNCHANGED);o=frame(last,HP,None);cdp=ho[440:1380,180:1120];cdp=cv2.resize(cdp,(400,400),interpolation=cv2.INTER_AREA);blend(o,cdp,630,330);enc.stdin.write(o.tobytes())
    v=vid(fr,i);P=panel(s,at,ov);cap=cv2.imread(f'ttc/{k}/{i:05d}.png',cv2.IMREAD_UNCHANGED)
    enc.stdin.write(frame(v,P,cap).tobytes());last=v
    if i<=B-12: lastP=P
for j in range(45): enc.stdin.write(frame(last,lastP,cv2.imread(f'ttc/{k}/cta{j:02d}.png',cv2.IMREAD_UNCHANGED)).tobytes())
enc.stdin.close();enc.wait();print('done',k)
