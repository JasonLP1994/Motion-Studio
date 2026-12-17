import json,math,subprocess,sys,re,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/tmp/claude-0/s/749570254930/scratchpad/v13/p/';FPS=30;W,H=2560,1440
D=json.load(open(R+'edl.json'));NF=D['NF'];WD=[]
for w_ in D['words']:
    if w_['w'].startswith('-') and WD: WD[-1]['w']+=w_['w'];WD[-1]['e']=w_['e']
    else: WD.append(dict(w_))
for w_ in WD:
    if w_['w']=='the' and False: pass
F=lambda p,s:ImageFont.truetype(p,s)
SER='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf';SERI='/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf';SERBI='/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'
INB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf';INX='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
RED=(158,27,36);DRED=(96,14,22);GRN=(18,72,52);GOLD=(232,182,76);GOLDL=(255,214,120);CREAM=(248,239,220);INK=(40,24,18);MUTE=(120,92,74)
TYPE={'VOCABULARY':GRN,'IDIOM':RED,'PHRASAL VERB':(176,118,20),'BONUS IDIOM':RED}
D0=ImageDraw.Draw(Image.new('RGBA',(8,8)))
def clamp(x):return min(max(x,0),1)
def ease(x):x=clamp(x);return 1-(1-x)**3
def eback(x):x=clamp(x);c=1.70158;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def shadow(im,r=24,o=(0,14),a=120):
    pad=r*3;S=Image.new('RGBA',(im.width+pad*2,im.height+pad*2),(0,0,0,0))
    al=im.split()[3].point(lambda v:v*a//255);sh=Image.new('RGBA',im.size,(10,5,3,255));sh.putalpha(al)
    S.paste(sh,(pad+o[0],pad+o[1]),sh);S=S.filter(ImageFilter.GaussianBlur(r));S.alpha_composite(im,(pad,pad));return S,pad
def wrap(s,f,maxw):
    out=[];cur=''
    for w in s.split():
        t=(cur+' '+w).strip()
        if D0.textlength(t,font=f)>maxw and cur: out.append(cur);cur=w
        else: cur=t
    return out+[cur]
def spaced(d,x,y,s,f,fill,sp):
    for ch in s: d.text((x,y),ch,font=f,fill=fill);x+=d.textlength(ch,font=f)+sp
def tw(s,f,sp=0):return D0.textlength(s,font=f)+sp*max(0,len(s)-1)
# ---------- ticket ----------
def ticket(kind,word,defin):
    w=1060;stub=150;fl=F(INB,34);fw=F(SER,104)
    fd=F(SERI,50)
    while D0.textlength(word,font=fw)>w-stub-130: fw=F(SER,fw.size-4)
    dl=wrap(defin,fd,w-stub-120);h=150+ (fw.size+20) + len(dl)*62+40
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    col=TYPE[kind]
    d.rounded_rectangle([0,0,w-1,h-1],26,fill=CREAM+(255,))
    d.rounded_rectangle([0,0,stub,h-1],26,fill=col+(255,));d.rectangle([stub-30,0,stub,h-1],fill=col+(255,))
    for y in range(18,h-10,34): d.ellipse([stub-9,y,stub+9,y+18],fill=(0,0,0,0))
    # punch notches
    for cy in (0,h): d.ellipse([stub-26,cy-26,stub+26,cy+26],fill=(0,0,0,0))
    st=Image.new('RGBA',(h,stub),(0,0,0,0));sd=ImageDraw.Draw(st);f2=F(INB,40);t='ADMIT ONE'
    spaced(sd,(h-tw(t,f2,10))/2,(stub-48)/2,t,f2,CREAM,10);im.alpha_composite(st.rotate(90,expand=True),(0,0))
    x=stub+60;spaced(d,x,50,kind,fl,col,7)
    d.line([x,100,w-60,100],fill=(214,196,168,255),width=3)
    d.text((x,118),word,font=fw,fill=INK)
    y=118+fw.size+24
    for l in dl: d.text((x,y),l,font=fd,fill=MUTE);y+=62
    # little star
    d.text((w-90,38),'★',font=F('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',46),fill=GOLD)
    return shadow(im)
def marquee(top,big,w=1100):
    fb=F(INB,116 if len(big)<14 else 92);ft=F(INB,40)
    h=330;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],34,fill=DRED+(250,));d.rounded_rectangle([16,16,w-17,h-17],24,outline=GOLD+(255,),width=5)
    bulbs=[]
    for x in range(44,w-30,52): bulbs+= [(x,36),(x,h-36)]
    for y in range(88,h-60,52): bulbs+= [(36,y),(w-36,y)]
    spaced(d,(w-tw(top,ft,8))/2,70,top,ft,GOLDL,8)
    d.text((w/2,200),big,font=fb,fill=CREAM,anchor='mm')
    return im,bulbs
def marq_frame(m,t,t0):
    im,b=m;im=im.copy();d=ImageDraw.Draw(im)
    for k,(x,y) in enumerate(b):
        on=(k+int((t-t0)*8))%3!=0
        d.ellipse([x-10,y-10,x+10,y+10],fill=(GOLDL if on else (120,80,30))+(255,))
    return shadow(im)
def card(lines,sub=None,w=1100,bg=CREAM,fg=INK,accent=RED):
    f=F(SER,92);fs=F(INB,40);ls=[]
    for l in lines: ls+=wrap(l,f,w-140)
    h=90+len(ls)*104+(70 if sub else 0)+40
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],36,fill=bg+(250,));d.rectangle([0,40,14,h-40],fill=accent+(255,))
    y=70
    if sub: spaced(d,70,y-10,sub,fs,accent,7);y+=70
    for l in ls: d.text((70,y),l,font=f,fill=fg);y+=104
    return shadow(im)
def wordlist(title,items,w=1100):
    ft=F(INB,44);fi=F(SER,70);h=150+len(items)*92+30
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],36,fill=GRN+(245,));d.rounded_rectangle([14,14,w-15,h-15],28,outline=GOLD+(255,),width=4)
    spaced(d,70,62,title,ft,GOLDL,7)
    for i,(a,b) in enumerate(items):
        y=140+i*92;d.text((70,y),a,font=fi,fill=CREAM);d.text((70+d.textlength(a,font=fi)+26,y+18),b,font=F(SERI,46),fill=(190,215,200))
    return shadow(im)
def sticker(s,rot=6):
    f=F(SERBI,62);w=int(tw(s,f)+80);h=110;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],55,fill=GOLD+(255,));d.text((w/2,h/2),s,font=f,fill=INK,anchor='mm')
    return shadow(im.rotate(rot,expand=True,resample=Image.BICUBIC),18,(4,10),110)
# ---------- timeline ----------
txt=[re.sub(r"[^a-z'-]","",w['w'].lower().replace('é','e')) for w in WD]
def T(ph,after=0):
    p=ph.lower().split()
    for i in range(len(WD)-len(p)+1):
        if WD[i]['s']>=after and all(txt[i+k].startswith(p[k]) for k in range(len(p))): return WD[i]['s']
    raise Exception(ph)
TERMS=[('heartwarming',0,'VOCABULARY','Heartwarming','Making you feel happy and comforted'),
('festive',0,'VOCABULARY','Festive','Associated with Christmas and celebration'),
('cheesy',0,'VOCABULARY','Cheesy','Overly sentimental or slightly ridiculous'),
('cliche',0,'VOCABULARY','Clichéd','Using overused ideas or storylines'),
('feel good',0,'VOCABULARY','Feel-good','Making people feel cheerful'),
('childhood',0,'VOCABULARY','Childhood classic','A film you loved as a child'),
('beloved',0,'VOCABULARY','Beloved','Loved by many people'),
('cult',0,'VOCABULARY','Cult classic','A film with a devoted following'),
('wholesome',0,'VOCABULARY','Wholesome','Positive, comforting and uplifting'),
('far',115,'VOCABULARY','Far-fetched','Difficult to believe'),
('plot',0,'VOCABULARY','Plot twist','An unexpected change in the story'),
('trip down',0,'IDIOM','A trip down memory lane','Remembering the past'),
('christmas spirit',140,'IDIOM','Get into the Christmas spirit','Start feeling festive'),
('smile',0,'IDIOM','Put a smile on your face','Make you feel happy'),
('look forward',0,'PHRASAL VERB','Look forward to','Feel excited about something ahead'),
('brings back',0,'PHRASAL VERB','Bring back','Make someone remember something'),
('guilty',0,'IDIOM','A guilty pleasure','Something you enjoy despite embarrassment'),
('heartstrings',0,'IDIOM','Pull at your heartstrings','Make you feel emotional'),
('recipe',0,'BONUS IDIOM','A recipe for success','Something very likely to succeed')]
KEYW=set()
EL=[]
def add(t0,t1,im,x,y,kind='pop',slot=None,dyn=None):EL.append(dict(t0=t0,t1=t1,im=im,x=x,y=y,kind=kind,dyn=dyn))
times=[]
for ph,af,k,wd,df in TERMS:
    t=T(ph,af)-0.12;times.append((t,k,wd,df))
    for i in range(len(WD)):
        if WD[i]['s']>=t and WD[i]['s']<t+1.6:
            p=ph.split()
            if txt[i].startswith(p[0]):
                for kk in range({'cult':2,'plot':2,'childhood':2,'trip down':4,'guilty':2,'recipe':3,'smile':2,'look forward':3,'christmas spirit':2,'heartstrings':1,'feel good':2,'brings back':2}.get(ph,len(p))): KEYW.add(i+kk)
                break
XR=2010  # right panel centre
slots=[[0,-1],[0,-1]]  # (end time)
for i,(t,k,wd,df) in enumerate(times):
    nxt=times[i+1][0] if i+1<len(times) else 1e9
    t1=min(max(t+4.2,min(nxt+2.4,t+6)),t+6.5)
    s=0 if slots[0][0]<=t else 1
    if slots[s][0]>t: s=0
    slots[s][0]=t1+0.2
    add(t,t1,ticket(k,wd,df),XR,250 if s==0 else 760,'ticket')
# hook / intro
MQ=marquee('SLOW ENGLISH PODCAST · EPISODE 1','CHRISTMAS MOVIES')
add(0.3,11.0,None,XR,330,'marq',dyn=('m',MQ))
add(1.0,11.0,sticker('with Jason',-5),XR+330,640,'stick')
tq=T('what is my');add(tq-0.1,tq+5.0,card(['What is my favourite Christmas movie?'],'THE QUESTION'),XR,330,'pop')
t3=T('grinch elf')-0.3
add(t3,T('go with')-0.2,card(['The Grinch','Elf','Die Hard'],'THE SHORTLIST',w=760),XR,300,'pop')
for ph,af,top,big,stk in [('go with',0,'NOW SHOWING · NO. 1','THE GRINCH',None),('another movie',0,'NOW SHOWING · NO. 2','DIE HARD','Yes, it counts!'),('talk about elf',0,'NOW SHOWING · NO. 3','ELF',None)]:
    t=T(ph,af)-0.1;m=marquee(top,big);add(t,t+3.6,None,XR,300,'marq',dyn=('m',m))
    if stk: add(t+0.9,t+3.6,sticker(stk,6),XR+300,620,'stick')
ty=T('your own time')-1.0
add(ty,T('what is your')-0.2,wordlist('MORE WORDS FOR YOUR ANSWER',[('nostalgic','bringing back fond memories'),('timeless','still enjoyable'),('overrated','not as good as people say'),('underrated','better than people realise'),('not my cup of tea','not for me'),('never gets old','enjoyable every time')]),XR,170,'pop')
tw_=T('what is your')-0.1
add(tw_,T('thank you')-0.3,card(['What is YOUR favourite Christmas movie?','Tell me in the comments!'],'YOUR TURN',w=980,bg=CREAM,accent=GRN),XR+20,300,'pop')
# ---------- captions ----------
def chunks():
    out=[];cur=[]
    for i,w in enumerate(WD):
        cur.append(i);t=' '.join(WD[j]['w'] for j in cur);nx=WD[i+1] if i+1<len(WD) else None
        if nx is None or w['w'][-1] in '.,?!' and len(cur)>=2 or len(t)>=30 or (nx and nx['s']-w['e']>0.45) or len(cur)>=6: out.append(cur);cur=[]
    return out
CH=chunks()
FC=F(INB,74)
def capfix(s):return s.replace('far -fetched','far-fetched').replace('-fetched','-fetched')
def draw_caps(ov,t):
    cur=None
    for i,c in enumerate(CH):
        t0=WD[c[0]]['s']-0.06;t1=min(WD[c[-1]]['e']+0.5,WD[CH[i+1][0]]['s']-0.06) if i+1<len(CH) else WD[c[-1]]['e']+0.8
        if t0<=t<t1: cur=c;break
    if not cur: return
    d=ImageDraw.Draw(ov);ws=[WD[j]['w'].replace('far','far') for j in cur];
    if ws[0] and ws[0][0].islower() and cur[0]>0 and WD[cur[0]-1]['w'][-1] in '.?!': ws[0]=ws[0][0].upper()+ws[0][1:]
    sp=d.textlength(' ',font=FC);wl=[d.textlength(s,font=FC) for s in ws];tot=sum(wl)+sp*(len(ws)-1)
    x=(W-tot)/2;y=1250
    started=[j for j in cur if WD[j]['s']-0.03<=t];last=started[-1] if started else None
    pad=24;d.rounded_rectangle([x-pad,y-14,x+tot+pad,y+96],26,fill=(20,10,8,120))
    for j,s,wl_ in zip(cur,ws,wl):
        key=j in KEYW;act=j==last and t<WD[j]['e']+0.3
        fill=GOLDL if key else ((255,255,255) if act else (226,216,200))
        yy=y-(8 if act else 0)
        d.text((x,yy),s,font=FC,fill=fill,stroke_width=7,stroke_fill=(30,14,10));x+=wl_+sp
# ---------- snow ----------
random.seed(3);FLK=[(random.random()*W,random.random()*H,random.uniform(3,9),random.uniform(40,110),random.random()*6.28) for _ in range(90)]
SNOW=[(0,11.3)]+[(T(p)-0.1,T(p)+3.5) for p in ['go with','another movie','talk about elf']]+[(T('what is your')-0.1,NF/30)]
def snow(ov,t):
    a=0
    for s0,s1 in SNOW:
        if s0<=t<s1: a=min(clamp((t-s0)/0.6),clamp((s1-t)/0.6))
    if a<=0: return
    d=ImageDraw.Draw(ov)
    for x,y,r,v,ph in FLK:
        yy=(y+v*t)%H;xx=x+30*math.sin(t*0.8+ph)
        d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(255,255,255,int(150*a)))
def place(ov,e,t):
    if not(e['t0']<=t<e['t1']):return
    u=t-e['t0'];out=clamp((e['t1']-t)/0.25);k=e['kind']
    if e['dyn']: im,pad=marq_frame(e['dyn'][1],t,e['t0'])
    else: im,pad=e['im']
    s=1;dx=dy=0;a=out
    if k in('pop','marq'): s=0.7+0.3*eback(u/0.35);a*=clamp(u/0.12)
    elif k=='ticket': dx=500*(1-ease(u/0.4));a*=clamp(u/0.15);s=1
    elif k=='stick': s=1.3-0.3*eback(u/0.3);a*=clamp(u/0.1)
    if k=='ticket' and out<1: dx=300*(1-out)
    if s!=1: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    if a<1: im=im.copy();im.putalpha(im.split()[3].point(lambda v:int(v*a)))
    x=int(e['x']-im.width/2+dx);y=int(e['y']-pad*s+dy)
    if x>=W or y>=H: return
    ov.alpha_composite(im.crop((max(0,-x),max(0,-y),im.width,im.height)),(max(0,x),max(0,y)))
def overlay(t):
    ov=Image.new('RGBA',(W,H),(0,0,0,0));snow(ov,t)
    for e in EL: place(ov,e,t)
    draw_caps(ov,t);return ov
if __name__=='__main__':
    if len(sys.argv)>1:
        for tt in sys.argv[1:]:
            t=float(tt);fr=round(t*FPS)
            r=subprocess.run(['ffmpeg','-v','error','-ss',f'{fr/FPS:.4f}','-i',R+'base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            b=Image.frombytes('RGB',(W,H),r).convert('RGBA');b.alpha_composite(overlay(t));b.convert('RGB').resize((960,540)).save(R+f'../w/g_{tt}.jpg')
        sys.exit()
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',R+'base.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',R+'gfx.mp4'],stdin=subprocess.PIPE)
    for i in range(NF):
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3:break
        b=Image.frombytes('RGB',(W,H),raw).convert('RGBA');b.alpha_composite(overlay(i/FPS));enc.stdin.write(b.convert('RGB').tobytes())
        if i%300==0:print(i,flush=True)
    enc.stdin.close();enc.wait()
