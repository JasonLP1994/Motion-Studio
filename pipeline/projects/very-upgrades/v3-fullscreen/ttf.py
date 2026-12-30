"""Full-screen TikToks: Jason fills the frame, graphics float in the space above his head, never on his face."""
import sys,json,math,subprocess,random
import numpy as np
ARG=sys.argv[1:]
src=open('/tmp/claude-0/s/749570254930/scratchpad/v14/p/gfx.py').read().split("if __name__=='__main__':")[0];G={};exec(src,G);globals().update({k:v for k,v in G.items() if not k.startswith('__')})
TW,TH,OY=1080,1920,260;R3='/tmp/claude-0/s/749570254930/scratchpad/v14/p3/'
HK={1:'Stop saying "very"',2:'Very tired? Very hungry?',3:'Upgrade "very happy"',4:'The most British word ever?',5:'Sound smarter at work',6:'Never say this to your boss',7:'Better than "very interesting"',8:'Can you upgrade these 5?',9:'Quiz: 5 work words'}
SEG={n:json.load(open(R+f'tt{n}.json')) for n in HK}
g_=np.ones(TH,np.float32);yy=np.arange(TH);g_=1-0.52*np.clip((720-yy)/260,0,1);g_*=1-0.35*np.clip((yy-1560)/360,0,1);GRAD=g_[:,None,None];BM=np.clip((648-yy[:660])/70,0,1).astype(np.float32)[:,None,None]
def YM(y):return 122+(y-150)*0.8
# noise/edge maps for the specials
_r=np.random.default_rng(4);NZ=np.zeros((480,270),np.float32)
for k_,a_ in ((5,1.0),(12,.6),(30,.4),(70,.3)): NZ+=a_*np.asarray(Image.fromarray((_r.random((int(k_*1.78)+2,k_+2))*255).astype(np.uint8)).resize((270,480),Image.BICUBIC),np.float32)/255
NZ=(NZ-NZ.min())/(NZ.max()-NZ.min());Y_,X_=np.mgrid[0:480,0:270].astype(np.float32);ED=np.minimum(np.minimum(X_,270-X_)/270*1.1,np.minimum(Y_,480-Y_)/480*1.6)
def tint(ov,m,col):
    a=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((TW,TH),Image.BILINEAR);l=Image.new('RGBA',(TW,TH),col+(0,));l.putalpha(a);ov.alpha_composite(l)
def fit(t,p,s,mw):
    while D0.textlength(t,font=F(p,s))>mw: s-=3
    return F(p,s)
def big(ov,t0,t,txt_,y,s,col,mw=990,path=INB,st=12,x=540,ab=False):
    y=y if ab else YM(y)
    u=t-t0
    if u<0: return
    k=0.75+0.25*eback(u/0.3);f=fit(txt_,path,s,mw);f=F(path,max(10,int(f.size*k)));a=int(255*clamp(u/0.1))
    ImageDraw.Draw(ov).text((x,y),txt_,font=f,fill=col+(a,),anchor='mm',stroke_width=st,stroke_fill=(0,0,0,a))
def pill(ov,txt_,y,s=52,path=SER,bg=(10,10,14,225),fg=WHITE,mk=None,a=1):
    y=YM(y);f=fit(txt_,path,s,880);w=D0.textlength(txt_,font=f)+(70 if mk is not None else 0);h=f.size*1.5;l=Image.new('RGBA',(TW,TH),(0,0,0,0));d=ImageDraw.Draw(l)
    d.rounded_rectangle([540-w/2-36,y-h/2,540+w/2+36,y+h/2],h/2,fill=bg);d.text((540-w/2,y),txt_,font=f,fill=fg,anchor='lm')
    if mk is not None: mark(d,540+w/2-44,y-22,44,mk,None if bg[0]<100 else ((20,130,60) if mk else (200,30,40)))
    if a<1: l.putalpha(l.split()[3].point(lambda v:int(v*a)))
    ov.alpha_composite(l)
def struck(ov,txt_,y,s,p,x=540,anchor='mm'):
    y=YM(y);f=F(SER,int(s*.92));d=ImageDraw.Draw(ov);w=d.textlength(txt_,font=f);x0=x-w/2 if anchor=='mm' else x
    d.text((x0,y),txt_,font=f,fill=(255,255,255) if p<=0 else (190,190,196),anchor='lm',stroke_width=8,stroke_fill=(0,0,0))
    if p>0: d.line([x0-10,y+8,x0-10+(w+20)*p,y+2],fill=RED,width=int(s*0.13))
    return w
def gfx(ov,t):
    s=FSRC[min(NF-1,int(t*FPS))]
    if s==1:
        tv=[T('very '+x,0,1) for x in('tired','hungry','happy')];tu=[T(x,0,1) for x in('exhausted','starving','delighted')];t10=T('ten|10',0,1);th=T('holiday',0,1);tn=T('nothing grammatically',0,1)
        if tv[0]-.1<=t<t10-.2:
            for j,(o,n) in enumerate((('very tired','EXHAUSTED'),('very hungry','STARVING'),('very happy','DELIGHTED'))):
                if t<tv[j]-.1: continue
                y=190+j*135;struck(ov,o,y,72,ease((t-tu[j]+.1)/.3),60,'lm')
                if t>=tu[j]-.1: big(ov,tu[j]-.1,t,n,y,86,GOLD,540,x=765)
        elif t10-.2<=t<th-.3: big(ov,t10-.2,t,'10',250,250,GOLD);big(ov,t10,t,'VOCABULARY UPGRADES',470,100,WHITE)
        elif th-.3<=t<tn-.2: big(ov,th-.3,t,'"VERY"',260,230,RED);pill(ov,'is going on holiday!',440,72,SERI,(255,214,90,250),INK)
        elif t>=tn-.2: big(ov,tn-.2,t,'"VERY" isn\'t wrong…',250,120,WHITE,path=SER);pill(ov,'…we just use it for everything',400,60)
    elif s in(2,3):
        k=next((i for i in range(10) if EV[i][0]-.1<=t<EV[i][3]+.15),None)
        if k is None:
            if s==3 and t<EV[5][0]: big(ov,0,t,'PROFESSIONAL',250,130,GOLD);big(ov,0,t,'ENGLISH',390,130,WHITE)
            elif s==2 and t>EV[4][3]: pill(ov,'Your turn',190,60,INB,(230,40,52,240));big(ov,0,t,'When did you last',310,88,WHITE,path=SER);big(ov,0,t,'feel exhausted, starving',410,80,GOLD,path=SER);big(ov,0,t,'or delighted?',510,80,GOLD,path=SER)
            elif s==3: big(ov,0,t,'MORE PRECISE',260,130,GOLD);pill(ov,'beats more complicated',420,66)
            return
        tn_,tw_,te_,_=EV[k];old,new,mean=UP[k][:3];ice=k==4;col=(180,230,255) if ice else GOLD
        if k==4 and 0<=t-tw_<4.2: u=t-tw_;r=.17*ease(u/1.6)*clamp((4.2-u)/.7);tint(ov,np.clip((r-ED+.13*(NZ-.5))/.06,0,1)*(.55+.4*NZ),(226,242,255))
        if k==3 and 0<=t-tw_<2.4: u=t-tw_;tint(ov,np.clip((.3-ED)/.3,0,1)**1.4*.8*abs(math.sin(u*math.pi*1.25))*math.exp(-u*.7),(225,10,20))
        p=ease((t-tw_+.15)/.35);y1=190 if t>=tw_-.15 else 330
        struck(ov,'very '+old,y1,92 if t>=tw_-.15 else 130,p)
        if t>=tw_-.05:
            dx=int(14*math.exp(-(t-tw_)*3)*math.sin((t-tw_)*70)) if k==3 else 0
            sz=int(182+(60*math.sin(clamp((t-tw_)/1.4)*math.pi) if k==6 else 0));big(ov,tw_-.05,t,new.upper(),335,sz,col,1050 if k==6 and t-tw_<1.4 else 960,x=540+dx)
            nt=NOTES.get(k)
            if nt and nt[0]-.1<=t<nt[0]+3.4:
                for q,tx in enumerate(nt[1:]):
                    mk=tx[-1]=='+' if tx[-2:] in(' +',' -') else None;pill(ov,tx[:-2] if mk is not None else tx,478+q*94,50,SER if q==0 else SERI,(255,214,90,250),INK,mk)
            else: pill(ov,'= '+mean,475,60,SERI)
            if k==0:
                d=ImageDraw.Draw(ov);q=ease((t-tw_-.2)/2.4);lv=1-.96*q;x0,y0=840,118;c=GREEN if lv>.5 else (GOLD if lv>.22 else RED)
                d.rounded_rectangle([x0,y0,x0+150,y0+70],12,fill=(0,0,0,200),outline=WHITE,width=6);d.rectangle([x0+152,y0+20,x0+164,y0+50],fill=WHITE)
                if lv>.1 or int(t*3)%2==0: d.rounded_rectangle([x0+12,y0+12,x0+12+max(9,126*lv),y0+58],6,fill=c)
    else:
        k=max([i for i in range(10) if t>=QT[i][0]-.1] or [0]);tq,ta=QT[k];a_,b_=Q[k]
        if k==4 and t>=ta+2.0: return
        f=F(SER,70);wds=(a_+' '+b_).split(' ');na=len(a_.split(' '));ls=wrap(a_+' '+b_,f,900);d=ImageDraw.Draw(ov);h=len(ls)*82+92
        d.rounded_rectangle([50,118,1030,118+h],36,fill=(10,10,14,205));d.text((86,138),f'QUESTION {k+1} / 10',font=F(INB,36),fill=GOLD);y=190;ix=0
        for l in ls:
            x=86
            for wd in l.split(' '): d.text((x,y),wd,font=f,fill=RED if na<=ix<na+2 else WHITE);x+=d.textlength(wd+' ',font=f);ix+=1
            y+=82
        cy=(118+h+(612 if t<ta-.05 else 512))/2
        hi=[i for i,h_ in enumerate(HOLDS) if h_<=t<h_+HN[i]]
        if hi:
            rem=HN[hi[0]]-(t-HOLDS[hi[0]]);r=min(110,(612-118-h)/2-10);d.ellipse([540-r,cy-r,540+r,cy+r],fill=(0,0,0,190),outline=(80,80,88),width=16);d.arc([540-r,cy-r,540+r,cy+r],-90,-90+360*(rem%1),fill=GOLD,width=16);d.text((540,cy),str(max(1,math.ceil(rem))),font=F(INB,int(r*1.2)),fill=WHITE,anchor='mm')
        elif t>=ta-.05: big(ov,ta-.05,t,UP[k][1].upper(),cy,150,GOLD,820,x=500,ab=True);mark(ImageDraw.Draw(ov),930,cy-45,90,True)
FC3=F(INB,64)
def capt(ov,t):
    if any(h_<=t<h_+n_ for h_,n_ in zip(HOLDS,HN)): return
    cur=None
    for i,c in enumerate(CH):
        t0=WDC[c[0]]['s']-.06;t1=min(WDC[c[-1]]['e']+.5,WDC[CH[i+1][0]]['s']-.06) if i+1<len(CH) else WDC[c[-1]]['e']+.8
        if t0<=t<t1: cur=c;break
    if not cur: return
    d=ImageDraw.Draw(ov);f=FC3;tot=lambda f:d.textlength(' '.join(WDC[j]['w'] for j in cur),font=f)
    while tot(f)>1000: f=F(INB,f.size-2)
    x=540-tot(f)/2;sp=d.textlength(' ',font=f);st=[j for j in cur if WDC[j]['s']-.03<=t];last=st[-1] if st else None
    for j in cur:
        w=WDC[j]['w'];k=re.sub(r'[^a-z]','',w.lower());act=j==last and t<WDC[j]['e']+.3;c=GOLD if k in UPW else (RED if k=='very' else ((255,255,255) if act else (222,222,228)))
        d.text((x,CY-(6 if act else 0)),w,font=f,fill=c,anchor='lm',stroke_width=9,stroke_fill=(0,0,0));x+=d.textlength(w,font=f)+sp
CY=556
def compose(raw,t,n,a,b):
    v=np.frombuffer(raw,np.uint8).reshape(1660,1080,3).astype(np.float32);fr=np.empty((TH,TW,3),np.float32);fr[OY:]=v;top=v[:6].mean(0);fr[:OY]=top[None]
    q=Image.fromarray(fr[:660].astype(np.uint8)).resize((135,82),Image.BOX).filter(ImageFilter.GaussianBlur(6)).resize((TW,660),Image.BICUBIC);fr[:660]=fr[:660]*(1-BM)+np.asarray(q,np.float32)*BM
    im=Image.fromarray((fr*GRAD).clip(0,255).astype(np.uint8)).convert('RGBA');ov=Image.new('RGBA',(TW,TH),(0,0,0,0))
    if t>=b:
        al=clamp((t-b)/.2);pill(ov,'Full lesson on YouTube',300,76,SER,(10,10,14,235),WHITE,None,al);pill(ov,'Follow for daily upgrades',440,62,INB,(255,196,64,250),INK,None,al)
    else:
        if t<a+2.6:
            u=t-a;al=min(1,u/.12+.3,(a+2.6-t)/.2);f=F(SER,104);ls=wrap(HK[n],f,900);h=len(ls)*118+70;l=Image.new('RGBA',(TW,TH),(0,0,0,0));d=ImageDraw.Draw(l);y0=int(300-h/2);d.rounded_rectangle([50,y0,1030,y0+h],44,fill=(255,214,90,255))
            for q,x_ in enumerate(ls): d.text((540,y0+35+59+q*118),x_,font=f,fill=INK,anchor='mm')
            l.putalpha(l.split()[3].point(lambda v:int(v*al)));ov.alpha_composite(l)
        else: gfx(ov,t)
        capt(ov,t)
    im.alpha_composite(ov);return im.convert('RGB')
SZ=1080*1660*3
def grab(fi):return subprocess.run(['ffmpeg','-v','error','-ss',f'{fi/30:.4f}','-i',R3+'base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
if ARG[0]=='prev':
    L=[(2,77),(3,129),(3,142),(6,281),(5,212),(4,176)] if len(ARG)>1 else [(1,1),(1,16),(1,24),(1,34),(1,42),(2,64),(2,69),(2,77),(3,110),(3,129),(3,142),(4,157),(4,176),(5,190),(5,212),(5,224),(6,238),(6,281),(7,300),(7,318),(8,347),(8,350),(9,412),(9,416),(3,152.9),(8,344.8)]
    W_=Image.new('RGB',(270*9,480*3))
    for i,(n,t) in enumerate(L): W_.paste(compose(grab(int(min(t,SEG[n]['b']-.05)*30)),t,n,SEG[n]['a'],SEG[n]['b']).resize((270,480)),((i%9)*270,(i//9)*480))
    W_.save(R3+'prev.jpg')
elif ARG[0]=='one': compose(grab(int(float(ARG[2])*30)),float(ARG[2]),int(ARG[1]),SEG[int(ARG[1])]['a'],SEG[int(ARG[1])]['b']).save(R3+'one.jpg')
else:
    for n in map(int,ARG):
        a,b=SEG[n]['a'],SEG[n]['b'];f0,f1=round(a*30),round(b*30)
        dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{f0/30:.4f}','-i',R3+'base.mp4','-frames:v',str(f1-f0),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',R3+f't{n}.mp4'],stdin=subprocess.PIPE);last=None
        for i in range(f1-f0+48):
            if i<f1-f0:
                r=dec.stdout.read(SZ);last=r if len(r)==SZ else last
            enc.stdin.write(compose(last,a+i/30,n,a,b).tobytes())
        enc.stdin.close();enc.wait();dec.wait();print('done',n,flush=True)
