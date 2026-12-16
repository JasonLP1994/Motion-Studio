import json,math,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/tmp/claude-0/s/749570254930/scratchpad/v12/p/';FPS=30;W,H=1080,1920
D=json.load(open(R+'edl.json'));NF=D['NF'];WD=D['words']
F=lambda p,s:ImageFont.truetype(p,s)
SER='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf';SERI='/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'
INB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf';INX='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
ESP=(46,29,20);CREAM=(247,236,219);CAR=(222,146,66);CARL=(255,196,120);MILK=(255,251,244);MOCHA=(120,78,52)
def ease_back(x):
    x=min(max(x,0),1);c=1.70158;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def ease(x): x=min(max(x,0),1);return 1-(1-x)**3
def clamp(x): return min(max(x,0),1)
def shadow(im,r=18,o=(0,10),a=110):
    pad=r*3;S=Image.new('RGBA',(im.width+pad*2,im.height+pad*2),(0,0,0,0))
    al=im.split()[3].point(lambda v:v*a//255);sh=Image.new('RGBA',im.size,(20,10,5,255));sh.putalpha(al)
    S.paste(sh,(pad+o[0],pad+o[1]),sh);S=S.filter(ImageFilter.GaussianBlur(r));S.alpha_composite(im,(pad,pad));return S,pad
def textw(d,s,f,sp=0): return d.textlength(s,font=f)+sp*max(0,len(s)-1)
def spaced(d,xy,s,f,fill,sp):
    x,y=xy
    for ch in s: d.text((x,y),ch,font=f,fill=fill);x+=d.textlength(ch,font=f)+sp
# ---------- prebuilt elements ----------
def step_card(n,verb,label=None,prog=None):
    fv=F(SER,200);fl=F(INB,38);d0=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    lab=label or f'STEP {n}'
    w=int(max(textw(d0,verb,fv),textw(d0,lab,fl,6))+120);w=max(w,600);h=380
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],46,fill=ESP+(240,));d.rounded_rectangle([10,10,w-11,h-11],38,outline=CAR+(255,),width=3)
    lw=textw(d,lab,fl,6);spaced(d,((w-lw)/2,38),lab,fl,CARL,6)
    vw=d.textlength(verb,font=fv);d.text(((w-vw)/2,80),verb,font=fv,fill=CREAM)
    p=prog if prog is not None else n;bw=(w-140)/5
    for i in range(5):
        x=70+i*bw;d.rounded_rectangle([x+4,h-58,x+bw-4,h-44],7,fill=(CAR if i<p else MOCHA)+(255,))
    return shadow(im)
def chip(s,fs=60,bg=CREAM,fg=ESP,ital=False):
    f=F(SERI if ital else SER,fs);d0=ImageDraw.Draw(Image.new('RGBA',(10,10)));tw=d0.textlength(s,font=f)
    w=int(tw+72);h=int(fs*1.55);im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],h//2,fill=bg+(255,));d.text((36,h/2),s,font=f,fill=fg,anchor='lm');return shadow(im,14,(0,8),90)
def note(lines,rot=-3):
    f1=F(SER,54);f2=F(SERI,44);d0=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    w=int(max(d0.textlength(lines[0],font=f1),d0.textlength(lines[1],font=f2))+90);h=190
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rectangle([0,0,w-1,h-1],fill=(255,233,160,255));d.rectangle([w//2-70,-10,w//2+70,26],fill=(255,255,255,150))
    d.text((45,30),lines[0],font=f1,fill=ESP);d.text((45,108),lines[1],font=f2,fill=MOCHA)
    im=im.rotate(rot,expand=True,resample=Image.BICUBIC);return shadow(im,16,(4,12),110)
def hook_title():
    f1=F(SER,112);f2=F(SERI,92);d0=ImageDraw.Draw(Image.new('RGBA',(10,10)))
    w=W;h=260;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    s1='Make a coffee';s2='in English';w1=d.textlength(s1,font=f1);w2=d.textlength(s2,font=f2)
    d.text(((w-w1)/2,10),s1,font=f1,fill=CREAM,stroke_width=10,stroke_fill=ESP)
    d.text(((w-w2)/2+40,128),s2,font=f2,fill=CARL,stroke_width=9,stroke_fill=ESP)
    return shadow(im,16,(0,8),120)
def recipe_card():
    f1=F(INB,32);f2=F(SER,82);f3=F(SERI,46);w=760;h=300
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],34,fill=CREAM+(250,))
    for y in range(110,h-30,52): d.line([60,y+44,w-60,y+44],fill=(226,208,184,255),width=2)
    spaced(d,(60,40),'EVERYDAY ENGLISH',f1,CAR,5);d.text((60,86),'My Morning Coffee',font=f2,fill=ESP);d.text((62,192),'5 verbs you use every day',font=f3,fill=MOCHA)
    # coffee ring stamp
    d.ellipse([w-150,30,w-50,130],outline=(170,110,70,140),width=6)
    return shadow(im)
def ribbon(s):
    f=F(SER,96);d0=ImageDraw.Draw(Image.new('RGBA',(10,10)));tw=d0.textlength(s,font=f);w=int(tw+140);h=150
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.polygon([(0,0),(w,0),(w-40,h/2),(w,h),(0,h),(40,h/2)],fill=CAR+(255,));d.text((w/2,h/2),s,font=f,fill=MILK,anchor='mm',stroke_width=3,stroke_fill=MOCHA)
    return shadow(im)
VERBS=['fill','boil','add','pour','stir']
def board(active,shown):
    w=700;h=820;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],44,fill=(38,40,36,238));d.rounded_rectangle([14,14,w-15,h-15],34,outline=(190,150,100,255),width=4)
    f1=F(INB,36);spaced(d,((w-textw(d,'REVIEW · 5 VERBS',f1,6))/2,48),'REVIEW · 5 VERBS',f1,CARL,6)
    d.line([80,110,w-80,110],fill=(110,104,92,255),width=2)
    fn=F(INB,44);fv=F(SER,104)
    for i,v in enumerate(VERBS):
        if i>=shown: continue
        y=140+i*132;a=i==active
        if a: d.rounded_rectangle([50,y+4,w-50,y+124],30,fill=CAR+(255,))
        d.ellipse([84,y+30,148,y+94],fill=(MILK if a else (70,70,62))+(255,));d.text((116,y+62),str(i+1),font=fn,fill=ESP if a else CREAM,anchor='mm')
        d.text((190,y+64),v,font=fv,fill=MILK if a else CREAM,anchor='lm')
    return shadow(im)
def cta():
    f1=F(SER,74);f2=F(INB,44);w=880;h=270
    im=Image.new('RGBA',(w,h+50),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],50,fill=MILK+(255,));d.polygon([(w/2-40,h-2),(w/2+40,h-2),(w/2,h+46)],fill=MILK+(255,))
    d.text((w/2,92),'How do you take',font=f1,fill=ESP,anchor='mm');d.text((w/2,170),'your coffee?',font=f1,fill=ESP,anchor='mm')
    spaced(d,((w-textw(d,'TELL ME IN THE COMMENTS',f2,3))/2,208),'TELL ME IN THE COMMENTS',f2,CAR,3)
    return shadow(im)
def verb_row():
    f=F(SER,54);d0=ImageDraw.Draw(Image.new('RGBA',(10,10)));ws=[int(d0.textlength(v,font=f)+50) for v in VERBS];gap=14
    w=sum(ws)+gap*4;h=86;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);x=0
    for v,ww in zip(VERBS,ws):
        d.rounded_rectangle([x,0,x+ww,h-1],43,fill=CREAM+(255,));d.text((x+ww/2,h/2),v,font=f,fill=ESP,anchor='mm');x+=ww+gap
    return shadow(im,14,(0,8),110)
# ---------- timeline ----------
def T(word,after=0,n=1):
    c=[w for w in WD if w['s']>=after-0.01 and w['w'].strip('.,?!').lower()==word.lower()];return c[0]['s']
E={}
EL=[]  # (t0,t1,img,pad,x_center,y_top,kind)
def add(t0,t1,el,xc,y,kind='pop'): EL.append(dict(t0=t0,t1=t1,im=el[0],pad=el[1],xc=xc,y=y,kind=kind))
add(0.0,2.40,hook_title(),540,70,'drop')
add(2.62,6.95,recipe_card(),540,250,'slide')
tf=T('fill',7);add(tf-0.12,9.75,step_card(1,'Fill'),540,250);add(tf+0.35,9.75,chip('fill the kettle'),540,690,'rise')
ts=T('switch',9.5);add(ts-0.05,12.2,note(['switch on','= turn on'],-4),560,700,'stick')
tb=T('boil',12);add(tb-0.15,13.05,step_card(2,'Boil'),540,250);add(tb+0.1,13.05,chip('let the water boil'),540,690,'rise')
ta=T('add',16);add(ta-0.12,19.42,step_card(3,'Add'),540,250);add(T('teaspoon',16)-0.05,19.42,chip('a teaspoon of coffee'),540,690,'rise')
tp=T('pour',19);add(tp+0.02,21.52,step_card(4,'Pour'),540,250);add(tp+0.4,21.52,chip('pour in the hot water'),540,690,'rise')
ta2=T('add',21);add(ta2,23.6,step_card(3,'Add',label='ADD · AGAIN',prog=4),540,250);add(T('splash',21)-0.02,23.6,chip('a splash of milk'),540,690,'rise')
add(T('milk',21)+0.15,23.6,note(['a splash','= a little bit'],3),620,860,'stick')
tst=T('stir',24);add(T('give',23)-0.05,26.25,step_card(5,'Stir'),540,250);add(tst-0.05,26.25,chip('give it a good stir'),540,690,'rise')
add(T('there',26)-0.05,27.55,ribbon('There we have it!'),540,330,'stamp')
add(T('function',28)-0.1,30.25,note(['function','= work properly'],-3),540,250,'stick')
TV=[T(v,32) for v in VERBS];trev=T('review',30)-0.2
BOARDS=[board(-1,0)]+[board(i,i+1) for i in range(5)]+[board(-1,5)]
add(T('useful',37)-0.5,T('how',40)-0.1,verb_row(),540,150,'drop')
add(T('how',40)-0.05,44.9,cta(),540,40,'pop')
# captions
def chunks():
    out=[];cur=[]
    for i,w in enumerate(WD):
        cur.append(w);txt=' '.join(x['w'] for x in cur);nx=WD[i+1] if i+1<len(WD) else None
        brk=nx is None or w['w'][-1] in '.,?!' or len(txt)>=15 or (nx and nx['s']-w['e']>0.35) or len(cur)>=3
        if brk: out.append(cur);cur=[]
    return out
CH=chunks()
FC=F(INB,70)
def face_scene(t): return t<2.50 or t>=37.37
def draw_caps(im,t):
    if TV[0]-0.25<=t<37.3: return  # board shows the words
    cur=None
    for i,c in enumerate(CH):
        t0=c[0]['s']-0.05;t1=min(c[-1]['e']+0.4,CH[i+1][0]['s']-0.05) if i+1<len(CH) else c[-1]['e']+0.8
        if t0<=t<t1: cur=c;break
    if not cur: return
    d=ImageDraw.Draw(im);txt=[w['w'] for w in cur];sp=d.textlength(' ',font=FC)
    ws=[d.textlength(x,font=FC) for x in txt];tw=sum(ws)+sp*(len(ws)-1)
    y=1505 if face_scene(t) else 1330;x=(W-tw)/2;k=ease_back((t-t0)/0.18)
    started=[w for w in cur if w['s']-0.03<=t];last=started[-1] if started else None
    for w,s,ww in zip(cur,txt,ws):
        on=w['s']-0.03<=t; active=w is last and t<w['e']+0.25
        fill=CARL if active else (MILK if on else (235,225,210))
        yy=y-(10 if active else 0)
        d.text((x,yy),s,font=FC,fill=fill,stroke_width=9,stroke_fill=ESP);x+=ww+sp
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
def steam(ov,t,cx,top,t0):
    if t<t0: return
    d=ImageDraw.Draw(ov)
    for j in range(3):
        ph=t*1.6+j*0.9;x0=cx-70+j*70
        pts=[(x0+14*math.sin(ph*2+yy/22),top-yy) for yy in range(0,110,6)]
        al=int(150*(0.5+0.5*math.sin(t*2+j)));d.line(pts,fill=(255,250,240,al),width=7,joint='curve')
VIG=None
def vign():
    y,x=np.mgrid[0:H,0:W];r=np.sqrt(((x-W/2)/(W*0.75))**2+((y-H/2)/(H*0.7))**2);return (1-0.28*np.clip(r-0.45,0,1)**1.5)[...,None].astype(np.float32)
VIG=vign()
def frame_overlay(t):
    ov=Image.new('RGBA',(W,H),(0,0,0,0))
    # grade gradient bottom for captions
    for e in EL: place(ov,e,t)
    for e in EL:
        if e['kind']=='pop' and e['y']==250 and e['im'].height>400 and e['t0']<=t<e['t1']: steam(ov,t,540,240,e['t0']+0.25)
    if TV[0]-0.25<=t<37.3:
        i=sum(1 for x in TV if t>=x-0.1);act=i-1 if (i and t<TV[i-1]+0.85) else -1
        if i==5 and t>TV[4]+0.85: act=-1
        b=BOARDS[0] if i==0 else (board(act,i) if act!=i-1 else BOARDS[i])
        e=dict(t0=TV[0]-0.25,t1=37.3,im=b[0],pad=b[1],xc=540,y=230,kind='pop');place(ov,e,t)
    draw_caps(ov,t)
    return ov
if __name__=='__main__':
    if len(sys.argv)>1:
        for tt in sys.argv[1:]:
            t=float(tt);fr=round(t*FPS)
            r=subprocess.run(['ffmpeg','-v','error','-ss',f'{fr/FPS:.4f}','-i',R+'base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            b=Image.frombytes('RGB',(W,H),r).convert('RGBA');b.alpha_composite(frame_overlay(t));b.convert('RGB').resize((540,960)).save(R+f'../f/g_{tt}.jpg')
        sys.exit()
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',R+'base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv420p',R+'gfx.mp4'],stdin=subprocess.PIPE)
    for i in range(NF):
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3: break
        a=np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(np.float32)*VIG
        b=Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA');b.alpha_composite(frame_overlay(i/FPS))
        enc.stdin.write(b.convert('RGB').tobytes())
        if i%150==0: print(i,flush=True)
    enc.stdin.close();enc.wait()
