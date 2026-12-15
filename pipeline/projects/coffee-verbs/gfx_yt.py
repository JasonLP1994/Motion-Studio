import json,math,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from gfx import (F,SER,SERI,INB,ESP,CREAM,CAR,CARL,MILK,MOCHA,ease_back,ease,clamp,textw,spaced,VERBS,WD,NF,T,CH)
R='/tmp/claude-0/s/749570254930/scratchpad/v12/p/';FPS=30;W,H=3840,2160
def shadow(im,r=30,o=(0,16),a=110):
    pad=r*3;S=Image.new('RGBA',(im.width+pad*2,im.height+pad*2),(0,0,0,0))
    al=im.split()[3].point(lambda v:v*a//255);sh=Image.new('RGBA',im.size,(20,10,5,255));sh.putalpha(al)
    S.paste(sh,(pad+o[0],pad+o[1]),sh);S=S.filter(ImageFilter.GaussianBlur(r));S.alpha_composite(im,(pad,pad));return S,pad
D0=ImageDraw.Draw(Image.new('RGBA',(10,10)))
def step_card(n,verb,label=None,prog=None):
    fv=F(SER,240);fl=F(INB,52);lab=label or f'STEP {n}'
    w=int(max(textw(D0,verb,fv),textw(D0,lab,fl,9))+170);w=max(w,760);h=470
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],62,fill=ESP+(240,));d.rounded_rectangle([14,14,w-15,h-15],52,outline=CAR+(255,),width=5)
    lw=textw(d,lab,fl,9);spaced(d,((w-lw)/2,52),lab,fl,CARL,9)
    vw=d.textlength(verb,font=fv);d.text(((w-vw)/2,100),verb,font=fv,fill=CREAM)
    p=prog if prog is not None else n;bw=(w-180)/5
    for i in range(5):
        x=90+i*bw;d.rounded_rectangle([x+6,h-78,x+bw-6,h-58],10,fill=(CAR if i<p else MOCHA)+(255,))
    return shadow(im)
def chip(s,fs=84):
    f=F(SER,fs);tw=D0.textlength(s,font=f);w=int(tw+110);h=int(fs*1.55)
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],h//2,fill=CREAM+(255,));d.text((55,h/2),s,font=f,fill=ESP,anchor='lm');return shadow(im,22,(0,12),90)
def note(lines,rot=-3):
    f1=F(SER,92);f2=F(SERI,74)
    w=int(max(D0.textlength(lines[0],font=f1),D0.textlength(lines[1],font=f2))+150);h=310
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rectangle([0,0,w-1,h-1],fill=(255,233,160,255));d.rectangle([w//2-110,-10,w//2+110,40],fill=(255,255,255,150))
    d.text((75,50),lines[0],font=f1,fill=ESP);d.text((75,180),lines[1],font=f2,fill=MOCHA)
    im=im.rotate(rot,expand=True,resample=Image.BICUBIC);return shadow(im,26,(6,18),110)
def hook_title():
    f1=F(SER,190);f2=F(SERI,160);w=1400;h=560
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    for i,s in enumerate(['Make a','coffee']): d.text((w/2,90+i*190),s,font=f1,fill=CREAM,anchor='mm',stroke_width=14,stroke_fill=ESP)
    d.text((w/2,470),'in English',font=f2,fill=CARL,anchor='mm',stroke_width=12,stroke_fill=ESP)
    return shadow(im,26,(0,12),120)
def recipe_card():
    f1=F(INB,52);f2=F(SER,136);f3=F(SERI,76);w=1260;h=500
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],56,fill=CREAM+(250,))
    for y in range(180,h-50,86): d.line([100,y+72,w-100,y+72],fill=(226,208,184,255),width=3)
    spaced(d,(100,66),'EVERYDAY ENGLISH',f1,CAR,8);d.text((100,140),'My Morning Coffee',font=f2,fill=ESP);d.text((104,318),'5 verbs you use every day',font=f3,fill=MOCHA)
    d.ellipse([w-250,50,w-80,220],outline=(170,110,70,140),width=10)
    return shadow(im)
def ribbon(s):
    f=F(SER,160);tw=D0.textlength(s,font=f);w=int(tw+230);h=250
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.polygon([(0,0),(w,0),(w-66,h/2),(w,h),(0,h),(66,h/2)],fill=CAR+(255,));d.text((w/2,h/2),s,font=f,fill=MILK,anchor='mm',stroke_width=5,stroke_fill=MOCHA)
    return shadow(im)
def board(active,shown):
    w=1150;h=1350;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],70,fill=(38,40,36,238));d.rounded_rectangle([22,22,w-23,h-23],54,outline=(190,150,100,255),width=6)
    f1=F(INB,60);t='REVIEW · 5 VERBS';spaced(d,((w-textw(d,t,f1,10))/2,78),t,f1,CARL,10)
    d.line([130,180,w-130,180],fill=(110,104,92,255),width=3)
    fn=F(INB,72);fv=F(SER,170)
    for i,v in enumerate(VERBS):
        if i>=shown: continue
        y=230+i*218;a=i==active
        if a: d.rounded_rectangle([80,y+6,w-80,y+204],50,fill=CAR+(255,))
        d.ellipse([140,y+52,246,y+158],fill=(MILK if a else (70,70,62))+(255,));d.text((193,y+105),str(i+1),font=fn,fill=ESP if a else CREAM,anchor='mm')
        d.text((310,y+108),v,font=fv,fill=MILK if a else CREAM,anchor='lm')
    return shadow(im)
def cta():
    f1=F(SER,124);f2=F(INB,62);w=1300;h=560
    im=Image.new('RGBA',(w+70,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([70,0,w+69,h-1],80,fill=MILK+(255,));d.polygon([(72,h/2-60),(72,h/2+60),(0,h/2)],fill=MILK+(255,))
    d.text((70+w/2,140),'How do you take',font=f1,fill=ESP,anchor='mm');d.text((70+w/2,280),'your coffee?',font=f1,fill=ESP,anchor='mm')
    t='TELL ME IN THE COMMENTS';spaced(d,(70+(w-textw(d,t,f2,4))/2,400),t,f2,CAR,4)
    return shadow(im)
def verb_stack():
    f=F(SER,120);w=900;h=5*180;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    for i,v in enumerate(VERBS):
        y=i*180;d.rounded_rectangle([0,y,w-1,y+150],75,fill=CREAM+(255,));d.text((90,y+75),f'{i+1}',font=F(INB,70),fill=CAR,anchor='mm');d.text((170,y+75),v,font=f,fill=ESP,anchor='lm')
    return shadow(im,24,(0,12),110)
def place(ov,e,t):
    im=e['im'];u=(t-e['t0']);out=clamp((e['t1']-t)/0.18);k=e['kind']
    if u<0 or t>=e['t1']: return
    s=1;dx=dy=0;a=out
    if k=='pop': s=0.6+0.4*ease_back(u/0.32);a*=clamp(u/0.12)
    elif k=='rise': dy=60*(1-ease(u/0.3));a*=clamp(u/0.2)
    elif k=='drop': dy=-80*(1-ease_back(u/0.4));a*=clamp(u/0.15)
    elif k=='slide': dx=-900*(1-ease(u/0.45))
    elif k=='stick': s=1.25-0.25*ease_back(u/0.3);a*=clamp(u/0.1)
    elif k=='stamp': s=1.6-0.6*ease(u/0.22);a*=clamp(u/0.1)
    if k=='slide' and out<1: dx=900*(1-out);a=1
    if s!=1: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    if a<1: al=im.split()[3].point(lambda v:int(v*a));im=im.copy();im.putalpha(al)
    x=int(e['xc']-im.width/2+dx);y=int(e['y']-e['pad']*s+dy-(im.height-e['im'].height)/2*0)
    ov.alpha_composite(im,(max(-im.width+1,min(W-1,x)) if x>=0 else 0,y) if x>=0 and y>=0 else (0,0),(0 if x>=0 else -x,0 if y>=0 else -y))
EL=[]
def add(t0,t1,el,xc,y,kind='pop'): EL.append(dict(t0=t0,t1=t1,im=el[0],pad=el[1],xc=xc,y=y,kind=kind))
CX=760;CY=150;CHY=CY+470+50;NX=3050
add(0.0,2.40,hook_title(),3130,700,'drop')
add(2.62,6.95,recipe_card(),900,150,'slide')
tf=T('fill',7);add(tf-0.12,9.75,step_card(1,'Fill'),CX,CY);add(tf+0.35,9.75,chip('fill the kettle'),CX,CHY,'rise')
ts=T('switch',9.5);add(ts-0.05,12.2,note(['switch on','= turn on'],-4),NX,220,'stick')
tb=T('boil',12);add(tb-0.15,13.05,step_card(2,'Boil'),CX,CY);add(tb+0.1,13.05,chip('let the water boil'),CX,CHY,'rise')
ta=T('add',16);add(ta-0.12,19.42,step_card(3,'Add'),CX,CY);add(T('teaspoon',16)-0.05,19.42,chip('a teaspoon of coffee'),CX,CHY,'rise')
tp=T('pour',19);add(tp+0.02,21.52,step_card(4,'Pour'),CX,CY);add(tp+0.4,21.52,chip('pour in the hot water'),CX,CHY,'rise')
ta2=T('add',21);add(ta2,23.6,step_card(3,'Add',label='ADD · AGAIN',prog=4),CX,CY);add(T('splash',21)-0.02,23.6,chip('a splash of milk'),CX,CHY,'rise')
add(T('milk',21)+0.15,23.6,note(['a splash','= a little bit'],3),NX,220,'stick')
tst=T('stir',24);add(T('give',23)-0.05,26.25,step_card(5,'Stir'),CX,CY);add(tst-0.05,26.25,chip('give it a good stir'),CX,CHY,'rise')
add(T('there',26)-0.05,27.55,ribbon('There we have it!'),1920,200,'stamp')
add(T('function',28)-0.1,30.25,note(['function','= work properly'],-3),NX,220,'stick')
TV=[T(v,32) for v in VERBS]
BOARDS=[board(-1,0)]+[board(i,i+1) for i in range(5)]+[board(-1,5)]
add(T('useful',37)-0.5,T('how',40)-0.1,verb_stack(),3130,560,'rise')
add(T('how',40)-0.05,44.9,cta(),3130,780,'pop')
FC=F(INB,124)
def face_scene(t): return t<2.50 or t>=37.37
def draw_caps(im,t):
    if TV[0]-0.25<=t<37.3: return
    cur=None
    for i,c in enumerate(CH):
        t0=c[0]['s']-0.05;t1=min(c[-1]['e']+0.4,CH[i+1][0]['s']-0.05) if i+1<len(CH) else c[-1]['e']+0.8
        if t0<=t<t1: cur=c;break
    if not cur: return
    d=ImageDraw.Draw(im);txt=[w['w'] for w in cur];sp=d.textlength(' ',font=FC)
    ws=[d.textlength(x,font=FC) for x in txt];tw=sum(ws)+sp*(len(ws)-1)
    if face_scene(t): y=1790;x=1300-tw/2
    else: y=1830;x=(W-tw)/2
    started=[w for w in cur if w['s']-0.03<=t];last=started[-1] if started else None
    for w,s,ww in zip(cur,txt,ws):
        on=w['s']-0.03<=t;active=w is last and t<w['e']+0.25
        fill=CARL if active else (MILK if on else (235,225,210))
        d.text((x,y-(16 if active else 0)),s,font=FC,fill=fill,stroke_width=15,stroke_fill=ESP);x+=ww+sp
def steam(ov,t,cx,top,t0):
    if t<t0: return
    d=ImageDraw.Draw(ov)
    for j in range(3):
        ph=t*1.6+j*0.9;x0=cx-110+j*110
        pts=[(x0+22*math.sin(ph*2+yy/34),top-yy) for yy in range(0,170,8)]
        al=int(150*(0.5+0.5*math.sin(t*2+j)));d.line(pts,fill=(255,250,240,al),width=11,joint='curve')
def vign():
    y,x=np.mgrid[0:H,0:W].astype(np.float32);r=np.sqrt(((x-W/2)/(W*0.7))**2+((y-H/2)/(H*0.75))**2);return (1-0.28*np.clip(r-0.45,0,1)**1.5)[...,None].astype(np.float32)
VIG=vign()
def frame_overlay(t):
    ov=Image.new('RGBA',(W,H),(0,0,0,0))
    for e in EL: place(ov,e,t)
    for e in EL:
        if e['kind']=='pop' and e['y']==CY and e['t0']<=t<e['t1']: steam(ov,t,CX,CY+60,e['t0']+0.25)
    if TV[0]-0.25<=t<37.3:
        i=sum(1 for x in TV if t>=x-0.1);act=i-1 if (i and t<TV[i-1]+0.85) else -1
        b=BOARDS[0] if i==0 else (BOARDS[i] if act==i-1 else BOARDS[6] if i==5 else board(-1,i))
        place(ov,dict(t0=TV[0]-0.25,t1=37.3,im=b[0],pad=b[1],xc=NX,y=170,kind='pop'),t)
    draw_caps(ov,t);return ov
if __name__=='__main__':
    src=R+'basey.mp4'
    if len(sys.argv)>1:
        for tt in sys.argv[1:]:
            t=float(tt);fr=round(t*FPS)
            r=subprocess.run(['ffmpeg','-v','error','-ss',f'{fr/FPS:.4f}','-i',src,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            b=Image.frombytes('RGB',(W,H),r).convert('RGBA');b.alpha_composite(frame_overlay(t));b.convert('RGB').resize((960,540)).save(R+f'../f/y_{tt}.jpg')
        sys.exit()
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',R+'gfxy.mp4'],stdin=subprocess.PIPE)
    for i in range(NF):
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3: break
        a=np.frombuffer(raw,np.uint8).reshape(H,W,3)*VIG
        b=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA');b.alpha_composite(frame_overlay(i/FPS))
        enc.stdin.write(b.convert('RGB').tobytes())
        if i%150==0: print(i,flush=True)
    enc.stdin.close();enc.wait()
