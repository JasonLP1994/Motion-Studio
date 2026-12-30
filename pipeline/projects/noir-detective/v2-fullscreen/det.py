"""Detective TikToks, FULL SCREEN Jason. Graphics float above his head, captions sit on his chest, nothing on his face.
usage: det.py prev | one K T | K [K...]"""
import sys,json,math,subprocess,re,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
cv2.setNumThreads(1)
B='/tmp/claude-0/s/749570254930/scratchpad/v11/';D=json.loads(open(B+'g/data.js').read()[12:].rstrip().rstrip(';'));C=D['C'];WS=D['W']
for i in range(len(WS)-1):   # caption fix: "final piece evidence. of" -> "final piece of evidence."
    if WS[i]['w']=='evidence.' and WS[i+1]['w']=='of': WS[i]['w'],WS[i+1]['w']='of','evidence.'
K=json.load(open(B+'w/segs.json'));TT=json.load(open(B+'tt.json'));HF=8950;HL=150;TAIL=48
TW,TH=1080,1920;HEAD=572
SE=B+'g/fonts/special-elite-latin-400-normal.woff2';CP=B+'g/fonts/courier-prime-latin-700-normal.woff2'
F=lru_cache(None)(lambda p,s:ImageFont.truetype(p,s))
RED=(226,38,48);DRED=(176,18,28);CREAM=(246,240,226);PAPER=(236,226,202);INK=(28,24,21);GREY=(178,174,166);GREEN=(40,140,70)
cl=lambda x,a=0,b=1:min(b,max(a,x));ease=lambda x:1-(1-cl(x))**3
def eback(x):x=cl(x);c=1.70158;return 1+(c+1)*(x-1)**3+c*(x-1)**2
D0=ImageDraw.Draw(Image.new('RGBA',(8,8)))
# ---------- text with IPA small-cap I ----------
def parts(s,p,z):
    for ch in re.split('(ɪ)',s):
        if ch: yield ('I',F(p,int(z*.74))) if ch=='ɪ' else (ch,F(p,z))
def tw(s,p,z):return sum(f.getlength(a) for a,f in parts(s,p,z))
def fit(s,p,z,mw):
    while tw(s,p,z)>mw: z-=2
    return z
def txt(d,x,y,s,p,z,col,anchor='m',sw=0):
    """baseline y"""
    if anchor=='m': x-=tw(s,p,z)/2
    for a,f in parts(s,p,z): d.text((x,y),a,font=f,fill=col,anchor='ls',stroke_width=sw,stroke_fill=(0,0,0,col[3] if len(col)>3 else 255));x+=f.getlength(a)
    return x
def rich(d,x,y,segs,p,z,anchor='m',sw=10):
    """segs [(text,colour)]"""
    if anchor=='m': x-=sum(tw(s,p,z) for s,_ in segs)/2
    x0=x
    for s,c in segs: txt(d,x,y,s,p,z,(0,0,0),'l',sw);x+=tw(s,p,z)
    x=x0
    for s,c in segs: txt(d,x,y,s,p,z,c,'l');x+=tw(s,p,z)
def ed(w,c=CREAM):return [(w[:-2],c),('ed',RED)]
def mark(d,x,y,s,ok,col=None):
    col=col or ((90,220,130) if ok else RED);w=max(4,int(s*.2))
    for c_,w_ in (((0,0,0),w+10),(col,w)):
        if ok: d.line([(x,y+s*.55),(x+s*.36,y+s*.9),(x+s,y+s*.1)],fill=c_,width=w_,joint='curve')
        else: d.line([(x,y+s*.1),(x+s*.85,y+s*.95)],fill=c_,width=w_);d.line([(x+s*.85,y+s*.1),(x,y+s*.95)],fill=c_,width=w_)
class G:
    def __init__(s,t):s.t=t;s.im=Image.new('RGBA',(TW,HEAD),(0,0,0,0));s.d=ImageDraw.Draw(s.im)
    def on(s,a,b=1e9):return a<=s.t<b
    def pop(s,t0,cx,cy,w,h,fn,a0=.12,amt=.25):
        """draw fn on a tile and pop it in"""
        u=s.t-t0
        if u<0: return
        k=1-amt+amt*eback(u/.3) if u<.3 else 1
        l=Image.new('RGBA',(int(w),int(h)),(0,0,0,0));fn(ImageDraw.Draw(l),l)
        if k!=1:l=l.resize((max(1,int(w*k)),max(1,int(h*k))),Image.BICUBIC)
        a=cl(u/a0)
        if a<1:l.putalpha(l.split()[3].point(lambda v:int(v*a)))
        s.im.alpha_composite(l,(max(0,int(cx-l.width/2)),max(0,int(cy-l.height/2)))) if l.width<=TW else None
    def big(s,t0,segs,y,z,p=SE,mw=990):
        if isinstance(segs,str):segs=[(segs,CREAM)]
        z=fit(''.join(a for a,_ in segs),p,z,mw)
        s.pop(t0,540,y,TW,z*1.7,lambda d,l:rich(d,540,z*1.15,segs,p,z,sw=11))
    def type(s,t0,segs,y,z,p=CP,cps=30,mw=1000,x=None):
        """typewriter line, baseline-centred at y"""
        if s.t<t0:return
        if isinstance(segs,str):segs=[(segs,CREAM)]
        full=''.join(a for a,_ in segs);z=fit(full,p,z,mw);n=int((s.t-t0)*cps)+1;x0=540-tw(full,p,z)/2 if x is None else x;out=[]
        for a,c in segs:
            if n<=0:break
            out.append((a[:n],c));n-=len(a)
        rich(s.d,x0,y,out,p,z,'l',9)
        if n<=0 and int(s.t*6)%2==0:pass
    def label(s,t0,tx,y=128,bg=DRED,fg=CREAM):
        z=38;w=tw(tx,SE,z)+56;s.pop(t0,540,y,w,62,lambda d,l:(d.rectangle([0,2,w,60],fill=bg),txt(d,w/2,45,tx,SE,z,fg)))
    def stamp(s,t0,tx,cx,cy,z=60,rot=-8,col=RED,mk=None):
        u=s.t-t0
        if u<0:return
        ex=0 if mk is None else z*1.05;w=int(tw(tx,SE,z)+ex+64);h=int(z*1.55);l=Image.new('RGBA',(w+20,h+20),(0,0,0,0));d=ImageDraw.Draw(l)
        d.rounded_rectangle([8,8,w+10,h+10],14,fill=(244,238,224,240),outline=col,width=8);txt(d,10+32+tw(tx,SE,z)/2,10+h*.68,tx,SE,z,col)
        if mk is not None:
            x=w-z*.95;yy=10+h*.24;s_=z*.62;ww=max(4,int(s_*.2))
            if mk:d.line([(x,yy+s_*.55),(x+s_*.36,yy+s_*.9),(x+s_,yy+s_*.1)],fill=col,width=ww,joint='curve')
            else:d.line([(x,yy),(x+s_*.9,yy+s_*.9)],fill=col,width=ww);d.line([(x+s_*.9,yy),(x,yy+s_*.9)],fill=col,width=ww)
        k=1.6-.6*ease(u/.18);l=l.resize((int(l.width*k),int(l.height*k)),Image.BICUBIC).rotate(-rot,expand=True,resample=Image.BICUBIC);a=cl(u/.06)
        if a<1:l.putalpha(l.split()[3].point(lambda v:int(v*a)))
        if l.width>TW:l=l.crop(((l.width-TW)//2,0,(l.width-TW)//2+TW,l.height))
        s.im.alpha_composite(l,(int(cl(cx-l.width/2,0,TW-l.width)),int(cl(cy-l.height/2,0,HEAD-1))))
    def tag(s,t0,cx,y,w,h,rows):
        """evidence card: rows [(text,font,size,colour,baseline)]"""
        def fn(d,l):
            d.rectangle([6,10,w-1,h-1],fill=(0,0,0,130));d.rectangle([0,4,w-7,h-7],fill=PAPER);d.ellipse([w/2-13,0,w/2+9,22],fill=RED,outline=(110,10,16),width=3)
            for tx,p,z,c,b in rows:txt(d,(w-7)/2,b,tx,p,fit(tx,p,z,w-36),c)
        s.pop(t0,cx,y+h/2,w,h,fn)
    def dots(s,t0,x,y,n,r=17):
        for i in range(n):
            u=s.t-t0-i*.12
            if u>0:q=r*eback(u/.25);s.d.ellipse([x+i*46-q,y-q,x+i*46+q,y+q],fill=RED,outline=(0,0,0),width=4)
    def shake(s,a,b,amp):
        if a<=s.t<b:
            o=Image.new('RGBA',s.im.size,(0,0,0,0));dx=int(amp*math.sin(s.t*95));o.paste(s.im,(dx,0));s.im=o;s.d=ImageDraw.Draw(o)
# ---------- per-TikTok graphics ----------
def pairs(g,L,y0=218,dy=0):
    """L: [(t,'watch','watched')] in a 2x2 grid"""
    for i,(t,a,b) in enumerate(L):
        cx=288 if i%2==0 else 792;y=y0+(i//2)*165
        if g.t>=t:g.pop(t,cx,y+40,490,170,lambda d,l,a=a,b=b:(txt(d,245,48,a,CP,44,GREY,sw=8),rich(d,245,122,ed(b),SE,fit(b,SE,84,460),sw=10)))
def g1(g):
    t=g.t
    if t<C['case']-.1:
        for i,(w,h,x_) in enumerate((('worked','h1','wid'),('watched','h2','wid2'),('played','h3','wid3'))):
            cx=190+i*350;t0=max(2.75+.12*i,C[h]);g.tag(t0,cx,112,330,290,[('EXHIBIT '+'ABC'[i],SE,30,DRED,62),(w,CP,66,INK,138)])
            g.stamp(C[x_],('work','watch','play')[i]+'-id',cx,332,46,-7+i*5,mk=False)
        if t<C['wid']-.6 and t>=C['three']+2.2:g.type(C['three']+2.2,[('3 different ',CREAM),('endings',RED)],470,58)
        if t>=C['prob']:g.type(C['prob'],[('pronunciation ',CREAM),('problem',RED)],475,58)
    elif t<C['hello']-.1:
        g.label(C['case']-.1,"TODAY'S INVESTIGATION");g.big(C['case']+.1,'THE CASE OF THE',250,96);g.big(C['case']+1.9,[('EXTRA SYLLABLE',RED)],385,124)
    elif t<C['common']-.2:
        g.label(C['hello'],'PHILLIPS ENGLISH');g.big(C['jason']-.1,'DET. JASON PHILLIPS',255,92);g.type(C['jason']+.7,'Pronunciation Division',385,56)
    elif t<C['ways']-.1:g.big(C['common']-.1,'COMMON MISTAKE',220,100);g.type(C['common']+1.2,'English pronunciation',360,58)
    elif t<C['sus']-.3:g.big(C['ways']-.1,[('3',RED),(' ways to say',CREAM)],215,104);g.big(33.0,[('-ed',RED)],365,190)
    else:
        for i,(k,s_) in enumerate((('st','/t/'),('sd','/d/'),('sid','/ɪd/'))):
            cx=190+i*350;g.tag(C['sus']-.2+i*.15,cx,130,330,300,[(f'SUSPECT {i+1}',SE,40,INK,80)]+([(s_,SE,120,DRED,210)] if t>=C[k] else [('?',SE,120,(170,158,134),210)]))
        if t>=C['exam']:g.type(C['exam'],"Let's examine the evidence",500,50)
def rulecard(g,t0,num,snd):g.label(t0,f'CASE FILE {num}');g.big(t0+.15,[('THE ',CREAM),(snd,RED),(' SOUND',CREAM)],310,128)
def g2(g):
    t=g.t
    if t<C['t1']-.2:rulecard(g,48.2,'01','/t/')
    elif t<C['trule']-.1:
        g.label(C['t1'],'EXHIBIT A');g.big(C['t1']+.9,ed('watched'),255,150)
        if t>=C['t1b']+1:g.type(C['t1b']+1,[('ends in a ',CREAM),('/t/',RED),(' sound',CREAM)],405,56)
        g.stamp(C['t1c'],'NOT "watch-id"',540,480,54,-4,mk=False)
    elif t<C['tex']-.1:
        g.label(C['trule'],'THE RULE');g.type(60.7,'Verb ends in a',222,60);g.big(C['tvl'],[('VOICELESS',RED),(' sound',CREAM)],310,100)
        if t<C['tpron']-.1:g.type(63.6,'(not T or D)',440,54)
        else:g.big(C['tpron']-.05,[('-ed = ',CREAM),('/t/',RED)],460,130)
    elif t<C['nosyl']-.1:
        g.label(C['tex'],'THE EVIDENCE');pairs(g,[(C['e1'],'watch','watched'),(C['e2'],'work','worked'),(C['e3'],'help','helped'),(C['e4'],'laugh','laughed')])
    elif t<C['tsent']-.1:g.big(C['nosyl'],[('+0',RED),(' syllables',CREAM)],235,140);g.type(86.2,[('just a ',CREAM),('/t/',RED),(' sound',CREAM)],420,66)
    elif t<C['tcount']-.1:
        g.label(C['tsent'],'TRY THIS SENTENCE');g.type(89.4,[('"I ',CREAM)]+ed('worked')+[(' late and',CREAM)],290,82,cps=16);g.type(91.4,ed('watched')+[(' a film."',CREAM)],400,82,cps=16)
    else:
        g.type(C['tcount']+.9,ed('worked')+[(' = ',CREAM)],220,82,x=120);g.dots(95.2,700,195,1,24)
        g.type(96.4,ed('watched')+[(' = ',CREAM)],335,82,x=120);g.dots(97.0,700,310,1,24)
        g.stamp(C['noext'],'NO EXTRA SYLLABLE',540,455,62,-4)
def g3(g):
    t=g.t
    if t<C['d1']-.2:rulecard(g,104.8,'02','/d/')
    elif t<C['dvd']-.5:
        g.label(C['d1'],'EXHIBIT B');g.big(C['d1']+.8,ed('played'),255,160)
        if t>=C['d1c']-1.2:g.type(C['d1c']-1.2,[('ends in a ',CREAM),('/d/',RED),(' sound',CREAM)],405,56)
        g.stamp(C['d1c'],'NOT "play-id"',540,480,54,-4,mk=False)
    elif t<C['vmean']-.1:
        g.label(C['dvd']-.4,'THE RULE');g.type(115.9,'Verb ends in a',222,60);g.big(117.2,[('VOICED',RED),(' sound',CREAM)],310,110)
        if t<C['dpron']-.1:g.type(118.7,'(not D)',440,54)
        else:g.big(C['dpron']-.05,[('-ed = ',CREAM),('/d/',RED)],460,130)
    elif t<C['test']-.1:g.big(C['vmean'],[('VOICED',RED)],215,130);g.type(125.1,'= your vocal cords',350,64);g.big(126.5,'VIBRATE',440,110);g.shake(126.5,128.4,7)
    elif t<C['sss']-.2:g.label(C['test'],'QUICK TEST');g.big(130.6,[('2 fingers',RED)],235,130);g.type(132.9,'on your throat',400,84)
    elif t<C['zzz']-.5:g.label(C['test'],'QUICK TEST');g.big(C['sss']-.1,'"sssss"',255,170);g.type(C['sss']+.5,'no vibration',435,70)
    elif t<C['dex']-1.0:
        g.label(C['test'],'QUICK TEST');g.big(C['zzz']-.2,[('"zzzzz"',RED)],255,170);g.shake(C['zzz']-.2,C['vs']-.6,9)
        if t<C['vs']-.1:g.type(C['feel']+1.9,'can you feel it?',435,70)
        else:g.big(C['vs']-.1,'= VOICED',420,100)
    elif t<C['dsent']-1.7:
        g.label(C['dex']-1,'MORE EVIDENCE');pairs(g,[(C['f1'],'play','played'),(C['f2'],'call','called'),(C['f3'],'clean','cleaned'),(C['f4'],'enjoy','enjoyed')])
    elif t<164.1:g.label(157.6,'TRY THIS SENTENCE');g.type(159.2,[('"I ',CREAM)]+ed('called')+[(' the client and',CREAM)],290,76,cps=16);g.type(161.6,ed('explained')+[(' the problem."',CREAM)],395,76,cps=16)
    elif t<C['down']-.1:g.stamp(164.9,'NO EXTRA SYLLABLE',540,300,74,-4)
    else:
        for i,s_ in enumerate(('/t/','/d/','/ɪd/')):g.tag(C['down']-.1+i*.1,190+i*350,112,330,290,[(f'SUSPECT {i+1}',SE,36,INK,66),(s_ if i<2 else '?',SE,100,DRED,165)])
        g.stamp(C['down']+.5,'CAUGHT',190,338,50,-8);g.stamp(C['down']+.8,'CAUGHT',540,338,50,-5)
        if t>=168.4:g.type(168.4,'one to go...',485,64)
def g4(g):
    t=g.t
    if t<173.8:g.label(170.0,'CASE FILE 03');g.big(171.9,[('THE ',CREAM),('EXTRA',RED)],235,130);g.big(172.4,'SYLLABLE',385,140)
    elif t<C['iadds']-.3:g.big(173.9,'THE FINAL SUSPECT',250,110);g.type(176.4,'this one is different...',400,60)
    elif t<C['ipr']-.1:g.big(C['iadds'],[('+1',RED)],225,210);g.big(179.6,'SYLLABLE',420,110)
    elif t<C['irule']-.1:g.big(C['ipr'],'We say',190,90);g.big(181.3,[('-ed = ',CREAM),('/ɪd/',RED)],360,170)
    elif t<C['g1']-.1:g.label(C['irule'],'THE RULE');g.type(184.9,'Verb ends in',235,70);g.big(185.8,[('/t/',RED),(' or ',CREAM),('/d/',RED)],370,150)
    elif t<C['listen']-.1:g.label(C['irule'],'THE EVIDENCE');pairs(g,[(C['g1'],'want','wanted'),(C['g2'],'need','needed'),(C['g3'],'start','started'),(C['g4'],'decide','decided')])
    elif t<C['correct']-.1:
        g.label(C['listen'],'COUNT THE SYLLABLES');A=[(C['c1'],[('want',CREAM)],1),(C['c2'],ed('wanted'),2)] if t<C['c3']-.1 else [(C['c3'],[('decide',CREAM)],2),(C['c4'],ed('decided'),3)]
        for i,(t0,sg,n) in enumerate(A):g.type(t0,sg,275+i*150,110,p=SE,x=130);g.dots(t0+.8,740,243+i*150,n,24)
    elif t<213:g.big(C['correct'],'EXTRA SYLLABLE',220,110);g.stamp(211.6,'CORRECT',540,390,90,-5,(30,120,60),True)
    elif t<C['valid']-.1:g.label(213.0,'TRY THIS SENTENCE');g.type(214.8,[('"I ',CREAM)]+ed('needed')+[(' some information,',CREAM)],290,72,cps=16);g.type(216.9,[('so I ',CREAM)]+ed('contacted')+[(' the manager."',CREAM)],395,72,cps=16)
    elif t<224.6:g.big(C['valid'],'AN EXTRA SYLLABLE',220,104);g.stamp(222.4,'VALID REASON',540,390,80,-5,(30,120,60),True)
    else:g.big(224.8,'ONE MORE THING...',300,120)
def g5(g):
    t=g.t
    if t<C['like']-.1:g.big(228.9,[('SOUNDS',RED)],225,160);g.big(230.1,'not spelling',400,110)
    elif t<C['live']-.2:
        g.label(C['like'],'EXHIBIT A');
        if t<C['liked']-.05:
            q=t>=C['silent']+.3;g.big(C['like'],[('lik',CREAM),('e',(120,116,110) if q else CREAM)],255,170)
            if t<C['k']-.1:g.type(C['silent']+.3,'the "e" is silent',430,62)
            else:g.type(C['k'],[('last sound: ',CREAM),('/k/',RED)],430,76)
        else:g.big(C['liked'],ed('liked'),255,170);g.big(239.7,[('= ',CREAM),('/t/',RED)],430,150)
    elif t<C['same']-.1:
        g.label(C['live'],'EXHIBIT B')
        if t<C['lived']-.05:g.big(C['live'],[('live',CREAM)],255,170);g.type(C['v'],[('last sound: ',CREAM),('/v/',RED)],430,76)
        else:g.big(C['lived'],ed('lived'),255,170);g.big(251.3,[('= ',CREAM),('/d/',RED)],430,150)
    elif t<C['rule']-.1:
        for i,(w,s_) in enumerate((('liked','/t/'),('lived','/d/'))):g.tag(C['same']+i*.15,290+i*500,130,440,290,[(w,CP,96,INK,115)]+([(s_,SE,130,DRED,245)] if t>=254.4 else []))
        g.type(C['same']+.2,'same ending, different sound',500,54)
    else:
        g.label(C['rule'],'THE COMPLETE RULE')
        for i,(k,a,s_,tt) in enumerate((('r1','T or D sound','/ɪd/',259.2),('r2','other voiceless','/t/',262.4),('r3','other voiced','/d/',265.4))):
            y=250+i*110;g.type(C[k],[(f'{i+1} ',RED),(a,CREAM)],y,64,x=70)
            if t>=tt:g.pop(tt,900,y-22,300,110,lambda d,l,s_=s_:rich(d,150,80,[('= ',CREAM),(s_,RED)],SE,82))
QZ=[('helped','/t/',302.0),('called','/d/',303.6),('decided','/ɪd/',305.35),('watched','/t/',307.1),('cleaned','/d/',C['a5']+.6),('invited','/ɪd/',C['a6']+.6)]
def g6(g,hold=None):
    t=g.t
    if t<273.0:
        for i,s_ in enumerate(('/t/','/d/','/ɪd/')):g.tag(271.6+i*.12,190+i*350,140,330,250,[(f'SUSPECT {i+1}',SE,36,INK,76),(s_,SE,110,DRED,195)])
    elif t<C['six']-.1:g.label(273.0,'CASE FILE 04');g.big(273.4,[('THE ',CREAM),('INTERROGATION',RED)],310,124)
    elif t<C['w1']-.15:g.big(C['six'],[('6',RED),(' words',CREAM)],215,150);g.type(C['decide']+1.2,[('/t/  /d/',RED),('  or  ',CREAM),('/ɪd/',RED),(' ?',CREAM)],405,88,p=SE)
    else:
        rv=t>=C['reveal'] and hold is None;done=t>=C['score']-.1
        g.label(C['w1'],'THE ANSWERS' if rv else '/t/   /d/   /ɪd/ ?')
        for i,(w,a,ta) in enumerate(QZ):
            x=56+(i%2)*388;y=250+(i//2)*105;t0=C['w%d'%(i+1)]-.1
            if t<t0:continue
            act=(not rv and hold is None and i==max(j for j in range(6) if t>=C['w%d'%(j+1)]-.1)) or (rv and ta-1.1<=t<ta+.6)
            if rv and t>=ta:
                g.type(t0,ed(w),y,54,x=x,cps=99);g.pop(ta,x+302,y-17,130,76,lambda d,l,a=a:(d.rounded_rectangle([4,6,126,70],10,fill=RED),txt(d,65,54,a,SE,48,CREAM)))
            else:g.type(t0,[(f'{i+1} ',RED),(w,(255,224,120) if act else CREAM)],y,58,x=x,cps=24)
        cx,cy=936,330
        if hold is not None:
            r=100;fr=hold%1;d=g.d;d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(0,0,0,205),outline=(90,86,80),width=14);d.arc([cx-r,cy-r,cx+r,cy+r],-90,-90+360*(1-fr),fill=RED,width=14)
            z=int(130*(1.18-.18*ease(fr/.25)));txt(d,cx,cy+z*.33,str(5-int(hold)),SE,z,CREAM);txt(d,cx,cy+158,'THINK...',SE,40,CREAM,sw=7)
        elif done:g.stamp(C['score']-.1,'?/6',cx,330,84,8)
def g7(g):
    t=g.t
    if t<C['read']-.1:g.label(312.5,'THE FINAL EVIDENCE');g.big(313.0,[('3',RED),(' sounds,',CREAM)],240,130);g.big(313.5,'1 sentence',385,120)
    elif t<316.45:g.big(C['read'],[('READ IT',CREAM),(' ALOUD',RED)],300,130)
    elif t<C['break']-.1:
        g.label(C['read'],'READ IT ALOUD')
        if t<322.4:
            for t0,sg,y in ((316.6,[('"I ',CREAM)]+ed('arrived')+[(' at the office,',CREAM)],265),(318.6,ed('checked')+[(' my emails',CREAM)],370),(320.4,[('and ',CREAM)]+ed('started')+[(' work.',CREAM)],475)):g.type(t0,sg,y,72,cps=16)
        else:
            for t0,sg,y in ((322.6,[('I ',CREAM)]+ed('called')+[(' a client,',CREAM)],265),(324.3,ed('finished')+[(' a report',CREAM)],370),(326.3,[('and ',CREAM)]+ed('needed')+[(' a coffee."',CREAM)],475)):g.type(t0,sg,y,72,cps=16)
    elif t<C['ret']-.1:
        g.label(C['break'],'3 SOUNDS, 1 SENTENCE' if t>=C['three2'] else 'THE BREAKDOWN')
        for i,(w,a) in enumerate((('arrived','/d/'),('checked','/t/'),('started','/ɪd/'),('called','/d/'),('finished','/t/'),('needed','/ɪd/'))):
            t0=C['b%d'%(i+1)];x=50+(i%2)*505;y=260+(i//2)*110
            if t<t0:continue
            g.type(t0,ed(w),y,68,x=x,cps=30);g.pop(t0+.35,x+405,y-20,140,86,lambda d,l,a=a:(d.rounded_rectangle([4,6,136,80],12,fill=RED),txt(d,70,61,a,SE,54,CREAM)))
    else:g.label(C['ret'],'BACK TO THE');g.big(C['ret']+1.2,[('ORIGINAL EVIDENCE',RED)],310,116)
GF={1:g1,2:g2,3:g3,4:g4,5:g5,6:g6,7:g7}
HOOK={1:['Stop saying','"work-id"'],2:['Case file 01:','the /t/ sound'],3:['Put your fingers','on your throat'],4:['When -ed adds','a syllable'],5:['Why "liked"','ends in a T'],6:['Can you crack','all 6?'],7:['3 sounds in','one sentence']}
CTA={1:('Next: Case File 01','Follow for the next case'),2:('Next: Case File 02','Follow for the next case'),3:('Next: Case File 03','Follow for the next case'),4:('Full case on YouTube','Follow for more evidence'),5:('Next: The Interrogation','Follow for the quiz'),6:('Comment your score','Full case on YouTube'),7:('Full case on YouTube','Follow for more cases')}
@lru_cache(None)
def hookcard(k):
    L=HOOK[k];z=min(fit(x,SE,122,860) for x in L);h=2*int(z*1.12)+88;l=Image.new('RGBA',(980,h+16),(0,0,0,0));d=ImageDraw.Draw(l)
    d.rectangle([10,16,979,h+15],fill=(0,0,0,120));d.rectangle([0,6,966,h],fill=PAPER);d.rectangle([0,6,18,h],fill=DRED)
    for i,x in enumerate(L):txt(d,492,int(42+z*.86+i*z*1.12),x,SE,z,INK if i==0 else DRED)
    return l.rotate(1.2,expand=True,resample=Image.BICUBIC)
def paste(base,l,cx,cy,a):
    if a<1:l=l.copy();l.putalpha(l.split()[3].point(lambda v:int(v*a)))
    base.alpha_composite(l,(int(cx-l.width/2),int(cy-l.height/2)))
def overlay(k,t,ta,tb,hold=None,tail=None):
    """returns RGBA for rows 0..HEAD"""
    g=G(t)
    if tail is not None:
        a,b_=CTA[k];g.t=tail;g.stamp(0,a,540,235,66,-3);g.pop(.25,540,395,TW,100,lambda d,l:(d.rectangle([540-tw(b_,SE,50)/2-34,8,540+tw(b_,SE,50)/2+34,90],fill=DRED),txt(d,540,66,b_,SE,50,CREAM)));return g.im
    u=t-ta;end=2.75 if k==1 else 2.6
    if hold is None and u<end:paste(g.im,hookcard(k),540,310,min(1,u/.12+.35,(end-u)/.2));return g.im
    if k==6:g6(g,hold)
    else:GF[k](g)
    return g.im
# ---------- captions: Jason's words on a dark strip under his chin ----------
CAPY=1462
CAPS=[[dict(w) for w in grp] for grp in D['caps']]
for i in range(len(CAPS)-1):   # "final piece evidence. / of Read the" -> "final piece of evidence. / Read the"
    if CAPS[i][-1]['w']=='evidence.' and CAPS[i+1][0]['w']=='of':
        q=CAPS[i+1].pop(0);e=CAPS[i][-1];CAPS[i].insert(-1,dict(w='of',s=e['s'],e=e['s']+.12));e['s']+=.15;e['e']=q['e']
@lru_cache(4)
def caplayout(ci):
    ws=[w['w'].replace("'",'’') for w in CAPS[ci]];z=62;sp=lambda z:F(CP,z).getlength(' ');W_=lambda L,z:sum(tw(w,CP,z) for w in L)+sp(z)*(len(L)-1)
    best=[ws]
    if W_(ws,z)>930:
        j=min(range(1,len(ws)),key=lambda j:max(W_(ws[:j],z),W_(ws[j:],z)));best=[ws[:j],ws[j:]]
        while max(W_(L,z) for L in best)>930:z-=2
    return best,z,[W_(L,z) for L in best]
def caption(im,t,ta,tb):
    ci=-1
    for i,c in enumerate(CAPS):
        s=c[0]['s']-.08;n=CAPS[i+1] if i+1<len(CAPS) else None;e=min(n[0]['s']-.08 if n else 1e9,c[-1]['e']+.8)
        if s<=t<e and c[0]['s']<tb and c[-1]['e']>ta+.05:ci=i
    if ci<0:return
    L,z,WD_=caplayout(ci);h=len(L)*int(z*1.22)+34;w=max(WD_)+64;l=Image.new('RGBA',(TW,h),(0,0,0,0));d=ImageDraw.Draw(l);x0=540-w/2;d.rectangle([x0,0,x0+w,h],fill=(8,8,8,218));d.rectangle([x0-10,0,x0,h],fill=RED);q=0
    for i,row in enumerate(L):
        x=540-WD_[i]/2;y=17+int(z*.92)+i*int(z*1.22)
        for tx in row:
            wd=CAPS[ci][q];act=wd['s']-.03<=t<wd['e']+.05;txt(d,x,y,tx,CP,z,(255,82,90) if act else CREAM,'l');x+=tw(tx,CP,z)+F(CP,z).getlength(' ');q+=1
    im.alpha_composite(l,(0,int(CAPY-h/2)))
# ---------- camera ----------
TR=np.array(json.load(open('track.json')));TR[:,2]+=80
def cam_build():
    o=0;cam=[];zi=0;since=-99;ZS=[1.0,1.10,1.03,1.17]
    med=lambda a,b,c:np.median(TR[(TR[:,0]>=a-.6)&(TR[:,0]<=b+.6)&(TR[:,1]<1700)&(TR[:,2]>300)][:,c]) if ((TR[:,0]>=a-.6)&(TR[:,0]<=b+.6)&(TR[:,1]<1700)&(TR[:,2]>300)).any() else None
    pcx,ptp=1170,440
    for i,(a,b) in enumerate(K):
        n=b-a;split=max(1,round(n/30/6.5));bounds=[round(n*j/split) for j in range(split+1)]
        if (o-since)/30>2.6 or (i and (a-K[i-1][1])/30>2.5):zi=(zi+1)%4;since=o
        for j in range(split):
            n0,n1=bounds[j],bounds[j+1];cx=med(a/30,b/30,1) if split==1 else med((a+n0)/30,(a+n1)/30,1);tp=med((a+n0)/30,(a+n1)/30,2)
            cx=pcx if cx is None else cx;tp=ptp if tp is None else tp;pcx,ptp=cx,tp
            cam.append([o+n0,o+n1,(a+n0)/30,ZS[zi] if j%2==0 else ZS[(zi+1)%4],cx,tp,i,j])
        o+=n
    return cam
CAM=cam_build()
# continuous takes glide between framings; real cuts jump
CAMF=np.zeros((D['N'],3))
for r in CAM:
    n=r[1]-r[0];q=np.arange(n)/max(n,1);CAMF[r[0]:r[1],0]=r[3]*(1+.028*q);CAMF[r[0]:r[1],1]=r[4];CAMF[r[0]:r[1],2]=r[5]
o=0
for a,b in K:
    n=b-a
    if n>150:
        k_=np.hanning(47);k_/=k_.sum()
        for c in range(3):CAMF[o:o+n,c]=np.convolve(np.pad(CAMF[o:o+n,c],23,'edge'),k_,'valid')
    o+=n
SRC=np.concatenate([np.arange(a,b) for a,b in K])
yy=np.arange(TH,dtype=np.float32)
DARK=(1-.62*np.clip((560-yy)/190,0,1))*(1-.30*np.clip((yy-1560)/360,0,1));xx=np.arange(TW,dtype=np.float32);VIG=(DARK[:,None]*(1-.16*((xx-540)/540)**2)[None])[...,None].astype(np.float32)
BM=np.clip((545-yy[:560])/95,0,1)[:,None,None].astype(np.float32)
CX0,CW=300,1960
def shot(fr,z,cx,tp):
    """fr: 2160x1960 BGR crop -> 1080x1920 graded"""
    s=max(.8*z,1366/(2160-tp));y0=600-tp*s;x0=540-(cx-CX0)*s;x0=min(0,max(TW-CW*s,x0))
    im=cv2.warpAffine(fr,np.float32([[s,0,x0],[0,s,y0]]),(TW,TH),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    f=im.astype(np.float32);g=(f[...,0]*.114+f[...,1]*.587+f[...,2]*.299)[...,None];f=g+.82*(f-g);f=(f-128)*1.05+128
    q=cv2.resize(cv2.GaussianBlur(cv2.resize(f[:560],(108,56),interpolation=cv2.INTER_AREA),(0,0),10,sigmaY=5),(TW,560),interpolation=cv2.INTER_CUBIC);f[:560]=f[:560]*(1-BM)+q*BM
    return np.clip(f*VIG,0,255).astype(np.uint8)
def comp(base,ov,t=None,ta=0,tb=0,cap=True):
    im=Image.fromarray(base[...,::-1]).convert('RGBA');im.alpha_composite(ov)
    if cap:caption(im,t,ta,tb)
    return im.convert('RGB').tobytes()
def rd(f,n=None):
    return ['ffmpeg','-v','error','-threads','2','-ss',f'{f/30:.4f}','-i',B+'dl/src.mp4']+(['-frames:v',str(n)] if n else [])+['-an','-vf',f'crop={CW}:2160:{CX0}:0,hqdn3d=1:1:4:4','-f','rawvideo','-pix_fmt','bgr24','-']
SZ=CW*2160*3
def still(k,t,hold=None,tail=None):
    c=TT[k-1];ta,tb=c['a']/30,c['b']/30;f=min(D['N']-1,int(t*30));r=subprocess.run(rd(int(SRC[f]),1),capture_output=True).stdout;b=shot(np.frombuffer(r,np.uint8).reshape(2160,CW,3),*CAMF[f])
    return Image.frombytes('RGB',(TW,TH),comp(b,overlay(k,t,ta,tb,hold,tail),t,ta,tb,hold is None and tail is None))
def render(k):
    c=TT[k-1];A,Z=c['a'],c['b'];ta,tb=A/30,Z/30
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','unsharp=5:5:0.35','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2',f'v{k}.mp4'],stdin=subprocess.PIPE)
    o=0;last=None;lc=None
    for a,b in K:
        s,e=max(A,o),min(Z,o+b-a)
        if s<e:
            p=subprocess.Popen(rd(a+s-o,e-s),stdout=subprocess.PIPE,bufsize=SZ)
            for i in range(s,e):
                r=p.stdout.read(SZ)
                if i==HF and k==6:
                    for j in range(HL):enc.stdin.write(comp(shot(last,lc[0]*(1+.05*j/HL),*lc[1:]),overlay(k,i/30,ta,tb,hold=j/30),cap=False))
                if len(r)==SZ:last=np.frombuffer(r,np.uint8).reshape(2160,CW,3)
                lc=CAMF[i];enc.stdin.write(comp(shot(last,*lc),overlay(k,i/30,ta,tb),i/30,ta,tb))
            p.stdout.close();p.wait()
        o+=b-a
    for j in range(TAIL):enc.stdin.write(comp(shot(last,lc[0]*(1+.03*j/TAIL),*lc[1:]),overlay(k,tb,ta,tb,tail=j/30),cap=False))
    enc.stdin.close();enc.wait();print('done',k,flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='prev':
        from concurrent.futures import ProcessPoolExecutor
        P=[tuple(x.split(':')) for x in a[2:]] 
        global one
        def one(q):
            k,t=q
            if t[0]=='h':return still(int(k),HF/30-.01,hold=float(t[1:]))
            if t[0]=='e':return still(int(k),TT[int(k)-1]['b']/30-.05,tail=float(t[1:]))
            return still(int(k),float(t))
        import multiprocessing as mp
        with mp.get_context('fork').Pool(4) as ex:R=ex.map(one,P)
        n=8;W_=Image.new('RGB',(n*250,math.ceil(len(R)/n)*444))
        for i,r in enumerate(R):W_.paste(r.resize((250,444),Image.LANCZOS),((i%n)*250,(i//n)*444))
        W_.save(a[1],quality=88)
    else:
        for k in a:render(int(k))
