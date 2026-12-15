import cv2,numpy as np,json,subprocess,sys,os
T=json.load(open('tt.json'));HX=json.load(open('headx.json'));FM=json.load(open('final_map.json'));H=FM['H']
k=sys.argv[1];c=[x for x in T if x['k']==k][0];A,B=c['a'],c['b']
bg=np.zeros((1920,1080,3),np.uint8);bg[:]=(43,20,20)
yy,xx=np.mgrid[0:1920,0:1080];dots=((yy%26-13)**2+(xx%26-13)**2)<9;bg[dots]=(60,32,32)
cw=1900;ch=int(cw*930/1080)
def vid(fr,i):
    x0=int(min(3840-cw,max(0,HX[i]-cw/2)));return cv2.resize(fr[40:40+ch,x0:x0+cw],(1080,930),interpolation=cv2.INTER_AREA)
def paste(out,png,x,y,w):
    h=int(png.shape[0]*w/png.shape[1]);p=cv2.resize(png,(w,h),interpolation=cv2.INTER_AREA);al=p[...,3:4].astype(np.float32)/255
    r=out[y:y+h,x:x+w];out[y:y+h,x:x+w]=(r*(1-al)+p[...,:3]*al).astype(np.uint8)
def frame(v,card,cap):
    out=bg.copy();out[990:1920]=v;paste(out,card,10,118,1060)
    paste(out,cap,0,0,1080) if cap is not None else None;return out
dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{A/30:.4f}','-i','base.mp4','-frames:v',str(B-A),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'tt/v{k}.mp4'],stdin=subprocess.PIPE)
last=None;lastcard=None
for i in range(A,B):
    if i in H:  # countdown hold
        hn=H.index(i)+1;fz=cv2.GaussianBlur(last,(0,0),14);fz=(fz*0.75).astype(np.uint8)
        for j in range(90):
            hc=cv2.imread(f'holds/h{hn}/card/{j:05d}.png',cv2.IMREAD_UNCHANGED);ho=cv2.imread(f'holds/h{hn}/ov/{j:05d}.png',cv2.IMREAD_UNCHANGED)
            o=frame(fz,hc,None);cd=ho[440:1560,1240:2600];paste(o,cd,250,1080,580);enc.stdin.write(o.tobytes())
    b=dec.stdout.read(3840*2160*3);fr=np.frombuffer(b,np.uint8).reshape(2160,3840,3)
    last=vid(fr,i);cc=cv2.imread(f'fr/card/{i:05d}.png',cv2.IMREAD_UNCHANGED)
    if i<=B-12: lastcard=cc
    enc.stdin.write(frame(last,cc,cv2.imread(f'ttc/{k}/{i:05d}.png',cv2.IMREAD_UNCHANGED)).tobytes())
for j in range(45):
    enc.stdin.write(frame(last,lastcard,cv2.imread(f'ttc/{k}/cta{j:02d}.png',cv2.IMREAD_UNCHANGED)).tobytes())
enc.stdin.close();enc.wait();print('done',k)
