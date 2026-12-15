import json,subprocess,sys,cv2,numpy as np
segs=json.load(open('w/segs.json'))
def src(t):
    f=round(t*30);o=0
    for k,a,b in segs:
        if f<o+(b-a): return k,(a+f-o)/30
        o+=b-a
CX,CY,CW=2620,300,1160  # card placement on 3840 frame
def comp(fr,card,ov):
    ch=int(CW*760/1100);c=cv2.resize(card,(CW,ch),interpolation=cv2.INTER_AREA)
    al=c[...,3:4].astype(np.float32)/255;reg=fr[CY:CY+ch,CX:CX+CW];fr[CY:CY+ch,CX:CX+CW]=(reg*(1-al)+c[...,:3]*al).astype(np.uint8)
    al=ov[...,3:4].astype(np.float32)/255;return (fr*(1-al)+ov[...,:3]*al).astype(np.uint8)
for t in sys.argv[1:]:
    t=float(t);k,st=src(t);n=f'{round(t*30):05d}'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{st:.3f}','-i',f'dl/{k}.mp4','-frames:v','1','tmp.png'])
    fr=cv2.imread('tmp.png');card=cv2.imread(f'tst/card/{n}.png',cv2.IMREAD_UNCHANGED);ov=cv2.imread(f'tst/ov/{n}.png',cv2.IMREAD_UNCHANGED)
    cv2.imwrite(f'cmp_{t:.2f}.jpg',cv2.resize(comp(fr,card,ov),(1280,720)),[cv2.IMWRITE_JPEG_QUALITY,85])
