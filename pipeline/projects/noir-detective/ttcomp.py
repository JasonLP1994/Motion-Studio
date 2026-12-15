import cv2,numpy as np,json,subprocess,sys
from comp import graphics,desat,scn
T=json.load(open('tt.json'));FM=json.load(open('final_map.json'));H=FM['H'];HL=FM['HL']
HX=json.load(open('headx.json'))
k=sys.argv[1];c=[x for x in T if x['k']==k][0];A,B=c['a'],c['b']
bg=np.zeros((1920,1080,3),np.uint8);bg[:]=(14,14,14)
cw=1800;ch=int(cw*920/1080)
def vid(fr,i):
    x0=int(min(3840-cw,max(0,HX[i]-cw/2)));return cv2.resize(fr[200:200+ch,x0:x0+cw],(1080,920),interpolation=cv2.INTER_AREA)
def blend(dst,png,x,y):
    h,w=png.shape[:2];al=png[...,3:4].astype(np.float32)/255;r=dst[y:y+h,x:x+w,:3];dst[y:y+h,x:x+w,:3]=(r*(1-al)+png[...,:3]*al).astype(np.uint8)
def fit(img,mw,mh):
    s=min(mw/img.shape[1],mh/img.shape[0]);return cv2.resize(img,(int(img.shape[1]*s),int(img.shape[0]*s)),interpolation=cv2.INTER_AREA)
def panel(s,at,ov):
    if at is not None and s in (1,2,3) and at[0:1400,0:1960,3].max()>0: return fit(at[0:1400,0:1960],1040,743)
    if at is not None and s in (0,4):
        pa=np.zeros((846,1810,4),np.uint8)
        for j in range(3):
            ink=at[0:846,2000+j*610:2000+j*610+570];base=np.zeros((846,570,4),np.uint8);base[...,:3]=(200,207,214);base[...,3]=255
            al=ink[...,3:4].astype(np.float32)/255;base[...,:3]=(base[...,:3]*(1-al)+ink[...,:3]*al).astype(np.uint8);pa[:,j*620:j*620+570]=base
        return fit(pa,1040,700)
    if ov is not None: return fit(ov[560:1160,1760:3760],1040,700)
    return None
def frame(v,P,cap):
    out=bg.copy();out[1000:1920]=v
    if P is not None: blend(out,P,(1080-P.shape[1])//2,120+(740-P.shape[0])//2)
    if cap is not None: blend(out,cap,0,0)
    return out
def noise(o):
    n=np.random.randint(-9,10,o.shape[:2],dtype=np.int16)[...,None];return np.clip(o.astype(np.int16)+n,0,255).astype(np.uint8)
dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{A/30:.4f}','-i','base.mp4','-frames:v',str(B-A),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','vignette=PI/5','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'tt/v{k}.mp4'],stdin=subprocess.PIPE)
last=lastP=None
for i in range(A,B):
    b=dec.stdout.read(3840*2160*3);fr=desat(np.frombuffer(b,np.uint8).reshape(2160,3840,3))
    s=scn(i);at=cv2.imread(f'fr/at/{i:05d}.png',cv2.IMREAD_UNCHANGED);ov=cv2.imread(f'fr/ov/{i:05d}.png',cv2.IMREAD_UNCHANGED)
    if s in (0,4): fr=graphics(fr,i,at)
    if i in H:
        hat=cv2.imread('holdfr/at/h0000.png',cv2.IMREAD_UNCHANGED);HP=panel(3,hat,None)
        for j in range(HL):
            ho=cv2.imread(f'holdfr/ov/h{j:04d}.png',cv2.IMREAD_UNCHANGED);o=frame(last,HP,None);cd=cv2.resize(ho[380:1180,2440:3240],(360,360),interpolation=cv2.INTER_AREA);blend(o,cd,700,620);enc.stdin.write(noise(o).tobytes())
    v=vid(fr,i);P=panel(s,at,ov);cap=cv2.imread(f'ttc/{k}/{i:05d}.png',cv2.IMREAD_UNCHANGED)
    o=frame(v,P,cap);enc.stdin.write(noise(o).tobytes());last=v
    if i<=B-12: lastP=P
for j in range(45): enc.stdin.write(noise(frame(last,lastP,cv2.imread(f'ttc/{k}/cta{j:02d}.png',cv2.IMREAD_UNCHANGED))).tobytes())
enc.stdin.close();enc.wait();print('done',k)
