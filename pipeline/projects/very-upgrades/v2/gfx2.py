import json,sys,subprocess,math
P='/tmp/claude-0/s/749570254930/scratchpad/v14/p2/'
src=open('/tmp/claude-0/s/749570254930/scratchpad/v14/p/gfx.py').read().split("if __name__=='__main__':")[0]
G={};exec(src,G);globals().update({k:v for k,v in G.items() if not k.startswith('__')})
CAM=json.load(open(P+'cam.json'));PL=json.load(open(P+'plan.json'));BRS=PL['brolls']
import numpy as np
CI=np.zeros(NF,int)
for i,c in enumerate(CAM): f0=round(c['o']*FPS);CI[f0:f0+c['n']]=i
def camat(fi):
    c=CAM[CI[min(fi,NF-1)]];T=c['n']/FPS;t=(fi-round(c['o']*FPS))/FPS;u=min(max(t/T,0),1)
    z=c['z0']+(c['z1']-c['z0'])*(1-(1-u)**2);return z,c['ax'],c['ay']
def rect2(r,z,ax,ay):
    w=3840/z;h=2160/z;x0=ax*(3840-w);y0=ay*(2160-h);s=2560/w
    return ((r[0]-x0)*s,(r[1]-y0)*s,(r[2]-x0)*s,(r[3]-y0)*s)
def inside(r):return r[0]>=8 and r[1]>=8 and r[2]<=W-8 and r[3]<=H-8
FLOAT={'main':(1540,150,2500,724),'L':(50,170,800,740),'R':(1760,170,2510,740)}
def floating(ov,img,box):
    x1,y1,x2,y2=box;w=int(x2-x1);h=int(w*img.height/img.width)
    im=img.resize((w,h),Image.BILINEAR);sh=Image.new('RGBA',(w+60,h+60),(0,0,0,0));d=ImageDraw.Draw(sh);d.rounded_rectangle([30,40,w+30,h+40],30,fill=(0,0,0,130))
    sh=sh.filter(ImageFilter.GaussianBlur(14));ov.alpha_composite(sh,(int(x1)-30,int(y1)-30));ov.alpha_composite(im,(int(x1),int(y1)))
def chip(ov,t):
    k=None
    for i in range(10):
        if EV[i][1]-0.1<=t<EV[i][3]+0.15: k=i
    if k is None: return
    old,new=UP[k][0],UP[k][1];f1=F(SER,58);f2=F(INB,70)
    w=int(D0.textlength('very '+old,font=f1)+D0.textlength(new.upper(),font=f2)+190);im=Image.new('RGBA',(w,130),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,129],30,fill=(10,10,14,230));x=36;d.text((x,30),'very '+old,font=f1,fill=GREY);ow=d.textlength('very '+old,font=f1);d.line([x,70,x+ow,70],fill=RED,width=6)
    x+=ow+30;tri(d,x,66,16,GOLD);d.text((x+50,26),new.upper(),font=f2,fill=GOLD);ov.alpha_composite(im,(80,90))
_rng=np.random.default_rng(4)
def _noise():
    n=np.zeros((360,640),np.float32)
    for k_,a_ in ((8,1.0),(20,0.6),(50,0.4),(120,0.3)):
        im=Image.fromarray((_rng.random((int(k_*0.5625)+2,k_+2))*255).astype(np.uint8)).resize((640,360),Image.BICUBIC);n+=a_*np.asarray(im,np.float32)/255
    return (n-n.min())/(n.max()-n.min())
_NZ=_noise();_yy,_xx=np.mgrid[0:360,0:640].astype(np.float32);_ED=np.minimum(np.minimum(_xx/640,1-_xx/640)*1.6,np.minimum(_yy/360,1-_yy/360)*1.1)
def tint(ov,mask,col):
    m=Image.fromarray((np.clip(mask,0,1)*255).astype(np.uint8)).resize((W,H),Image.BILINEAR);l=Image.new('RGBA',(W,H),col+(0,));l.putalpha(m);ov.alpha_composite(l)
def special(ov,t):
    u=t-EV[4][1]                       # freezing: frost creeps in from the edges
    if 0<=u<4.2:
        r=0.20*ease(u/1.6)*clamp((4.2-u)/0.7);tint(ov,np.clip((r-_ED+0.13*(_NZ-0.5))/0.06,0,1)*(0.55+0.4*_NZ),(226,242,255))
    u=t-EV[3][1]                       # furious: red pulse
    if 0<=u<2.4:
        tint(ov,np.clip((0.34-_ED)/0.34,0,1)**1.4*0.85*abs(math.sin(u*math.pi*1.25))*math.exp(-u*0.7),(225,10,20))
    u=t-EV[6][1]                       # enormous: outgrows the screen
    if 0<=u<1.9:
        f=F(INB,int(60+275*ease(u/0.7)));a=clamp((1.9-u)/0.3);l=Image.new('RGBA',(W,H),(0,0,0,0))
        ImageDraw.Draw(l).text((W/2,1125),'ENORMOUS',font=f,fill=GOLD+(int(255*a),),anchor='mm',stroke_width=10,stroke_fill=(0,0,0,int(255*a)));ov.alpha_composite(l)
def overlay2(t,fi):
    ov=Image.new('RGBA',(W,H),(0,0,0,0));src=FSRC[min(fi,NF-1)];z,ax,ay=camat(fi)
    inb=any(b['a']<=t<b['b'] for b in BRS)
    if inb:
        if src in(2,3): chip(ov,t)
        caps(ov,t);return ov
    if src==1: scene1(ov,t)
    elif src in(2,3):
        special(ov,t)
        r0=rect(SCR['main'],1.0);w=int((r0[2]-r0[0])*0.956);h=int((r0[3]-r0[1])*0.956)
        img=screen_main(t,w,h)
        if img:
            r=rect2(SCR['main'],z,ax,ay)
            uf=t-EV[3][1]
            if 0<=uf<1.2: j_=16*math.exp(-uf*3);r=(r[0]+j_*math.sin(uf*70),r[1]+j_*math.cos(uf*61),r[2]+j_*math.sin(uf*70),r[3]+j_*math.cos(uf*61))
            if inside(r): put_screen(ov,img,r)
            else:
                b_=(max(30,int(r[0]-4)),int(r[1]-4),min(W-30,int(r[2]+4)),int(r[3]+4));ov.alpha_composite(screen_main(t,b_[2]-b_[0],b_[3]-b_[1]),(b_[0],b_[1]))
        for k,(tt,a,b) in NOTES.items():
            if tt-0.1<=t<min(tt+3.4,EV[k][3]):
                im=NOTEIM[k];s=1.15-0.15*eback((t-tt+0.1)/0.3);im2=im.resize((int(im.width*s),int(im.height*s)))
                ov.alpha_composite(im2,(int(2060-im2.width/2),int(950)))
    elif src==4 and TSW and t>=TSW:
        u_=t-TSW;tv=T('please',TSW,4)
        im=Image.new('RGBA',(960,420),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([0,0,959,419],34,fill=(10,10,14,228))
        if t<tv-0.2:
            d.text((480,120),'Lessons & courses',font=F(SER,64),fill=WHITE,anchor='mm');d.text((480,250),'phillipsenglish.com',font=F(INB,76),fill=GOLD,anchor='mm')
        else:
            d.text((480,110),'Please don\'t say',font=F(SER,64),fill=WHITE,anchor='mm');d.text((480,215),'"very good"',font=F(INB,80),fill=RED,anchor='mm');d.text((480,320),'say EXCELLENT',font=F(INB,62),fill=GOLD,anchor='mm')
        ov.alpha_composite(im,(1590,560))
        if u_<0.35: ov.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(255*(1-u_/0.35)))))
    elif src==4:
        if TSW and TSW-0.12<=t<TSW: ov.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(255*(t-TSW+0.12)/0.12))))
        for side in 'LR':
            r0=rect(SCR[side],1.0);w=int((r0[2]-r0[0])*0.956);h=int((r0[3]-r0[1])*0.956)
            img=screen_quiz(t,side,w,h)
            if img:
                r=rect2(SCR[side],z,ax,ay)
                if inside(r): put_screen(ov,img,r)
                else:
                    b_=(max(30,int(r[0]-4)),int(r[1]-4),min(W-30,int(r[2]+4)),int(r[3]+4));im_=screen_quiz(t,side,b_[2]-b_[0],b_[3]-b_[1])
                    if im_: ov.alpha_composite(im_,(b_[0],b_[1]))
    caps(ov,t);return ov
def frames_broll(fi):
    for j,b in enumerate(BRS):
        f0=round(b['a']*FPS);f1=round(b['b']*FPS)
        if f0<=fi<f1: return j,fi-f0
    return None
if __name__=='__main__':
    if sys.argv[1]!='run':
        for tt in sys.argv[1:]:
            t=float(tt);fr=round(t*FPS);bb=frames_broll(fr)
            if bb: r=subprocess.run(['ffmpeg','-v','error','-ss',f'{bb[1]/FPS:.4f}','-i',P+f'br/{bb[0]:02d}.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            else: r=subprocess.run(['ffmpeg','-v','error','-ss',f'{fr/FPS:.4f}','-i',P+'base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            b=Image.frombytes('RGB',(W,H),r).convert('RGBA');b.alpha_composite(overlay2(t,fr));b.convert('RGB').resize((960,540)).save(P+f'g_{tt}.jpg')
        sys.exit()
    a0=int(sys.argv[2]);a1=int(sys.argv[3])
    dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a0/FPS:.4f}','-i',P+'base.mp4','-frames:v',str(a1-a0),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',P+f'gfx_{a0}.mp4'],stdin=subprocess.PIPE)
    bdec=None;bj=None
    for i in range(a0,a1):
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3:break
        bb=frames_broll(i)
        if bb:
            if bj!=bb[0]:
                bj=bb[0];bdec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{bb[1]/FPS:.4f}','-i',P+f'br/{bj:02d}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
            r2=bdec.stdout.read(W*H*3)
            if len(r2)==W*H*3: raw=r2
        else: bj=None
        b=Image.frombytes('RGB',(W,H),raw).convert('RGBA');b.alpha_composite(overlay2(i/FPS,i));enc.stdin.write(b.convert('RGB').tobytes())
        if i%600==0:print(i,flush=True)
    enc.stdin.close();enc.wait()
