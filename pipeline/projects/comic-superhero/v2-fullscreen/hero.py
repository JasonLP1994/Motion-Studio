"""Superhero TikToks, FULL SCREEN Jason: comic graphics above the head, captions on the chest, nothing on the face.
hero.py prev OUT K:T K:hN:SEC K:eSEC ... | hero.py K [K...]"""
import sys,json,math,subprocess,re,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv2.setNumThreads(1)
B='/tmp/claude-0/s/749570254930/scratchpad/av/';s_=open(B+'g/data.js').read();D=json.loads(s_[s_.index('=')+1:].rstrip().rstrip(';'));C=D['C']
K=json.load(open(B+'w/segs.json'));TT=json.load(open(B+'tt.json'));H=json.load(open(B+'final_map.json'))['H'];HL=90;TAIL=48;TW,TH=1080,1920;HEAD=590;CAPY=1475
BG=B+'g/fonts/bangers-latin-400-normal.woff2';LX=B+'g/fonts/lexend-latin-%d-normal.woff2'
F=lru_cache(None)(lambda p,s:ImageFont.truetype(p,s));L7,L8,L6=LX%700,LX%800,LX%600
YEL=(255,225,77);RED=(226,38,42);INK=(17,17,17);CREAM=(255,248,214);WHITE=(255,255,255)
THEME={1:(18,62,170),2:(18,62,170),3:(10,92,44),4:(10,92,44),5:(10,92,44),6:(176,44,16),7:(176,44,16),8:(176,44,16),9:(70,36,170)}
cl=lambda x,a=0,b=1:min(b,max(a,x));ease=lambda x:1-(1-cl(x))**3
def back(x):x=cl(x);c=1.70158;return 1+(c+1)*(x-1)**3+c*(x-1)**2
W_=lambda s,p,z:F(p,z).getlength(s)
def fit(s,p,z,mw):
    while W_(s,p,z)>mw:z-=2
    return z
def out(d,x,y,s,p,z,col,anchor='ms',sw=9,sh=7):
    """comic lettering: black outline + hard shadow"""
    if sh:d.text((x+sh,y+sh),s,font=F(p,z),fill=INK,anchor=anchor,stroke_width=sw,stroke_fill=INK)
    d.text((x,y),s,font=F(p,z),fill=col,anchor=anchor,stroke_width=sw,stroke_fill=INK)
def wrap(s,p,z,mw):
    L=[];c=''
    for w in s.split():
        if c and W_(c+' '+w,p,z)>mw:L.append(c);c=w
        else:c=(c+' '+w).strip()
    return L+[c]
@lru_cache(None)
def icon(n,z):return Image.open(f'{B}p3/ic/{n}.png').convert('RGBA').resize((z,z),Image.LANCZOS)
@lru_cache(None)
def burst(w,h,col=YEL):
    im=Image.new('RGBA',(w+16,h+16),(0,0,0,0));d=ImageDraw.Draw(im);n=14;P=[]
    for i in range(n*2):
        a=i/(n*2)*math.tau;r=(.66 if i%2 else 1)*(1+((i*37)%7-3)*.02);P.append((w/2+math.cos(a)*w*.47*r,h/2+math.sin(a)*h*.47*r))
    d.polygon([(x+9,y+9) for x,y in P],fill=INK);d.polygon(P,fill=col);d.line(P+P[:2],fill=INK,width=8,joint='curve');return im
class G:
    def __init__(s,t):s.t=t;s.im=Image.new('RGBA',(TW,HEAD),(0,0,0,0))
    def put(s,t0,cx,cy,l,rot=0,rise=False,t1=None):
        u=s.t-t0
        if u<0:return
        k=1 if rise else (.72+.28*back(u/.3) if u<.3 else 1);dy=(1-ease(u/.35))*24 if rise else 0;a=cl(u/.1)
        if rot:l=l.rotate(rot,expand=True,resample=Image.BICUBIC)
        if k!=1:l=l.resize((max(1,int(l.width*k)),max(1,int(l.height*k))),Image.BICUBIC)
        if a<1:l=l.copy();l.putalpha(l.split()[3].point(lambda v:int(v*a)))
        c=Image.new('RGBA',s.im.size,(0,0,0,0));c.paste(l,(int(cx-l.width/2),int(cy-l.height/2+dy)));s.im.alpha_composite(c)
    def word(s,t0,cx,cy,tx,z,col=YEL,p=BG,mw=980,rot=0):
        z=fit(tx,p,z,mw);w=int(W_(tx,p,z))+60;h=int(z*1.35)+20;l=Image.new('RGBA',(w,h),(0,0,0,0));out(ImageDraw.Draw(l),w/2,h/2+z*.36,tx,p,z,col,sw=max(5,z//13));s.put(t0,cx,cy,l,rot)
    def ic(s,t0,cx,cy,n,z,star=True,rot=0):
        if star:
            b=burst(int(z*1.75),int(z*1.55)).copy();i=icon(n,z);b.alpha_composite(i,((b.width-z)//2-4,(b.height-z)//2-4));s.put(t0,cx,cy,b,rot)
        else:s.put(t0,cx,cy,icon(n,z),rot)
    def badge(s,t0,tx,cx=540,cy=128,bg=RED,fg=WHITE):
        z=46;w=int(W_(tx,BG,z))+52;l=Image.new('RGBA',(w+12,84),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle([7,9,w+9,79],10,fill=INK);d.rounded_rectangle([2,2,w,70],10,fill=bg,outline=INK,width=5);d.text((w/2+1,53),tx,font=F(BG,z),fill=fg,anchor='ms');s.put(t0,cx,cy,l,2)
    def box(s,t0,cy,tx,label='MEANING',z=52,w=960,bg=CREAM):
        L=wrap(tx,L7,z,w-76)
        while len(L)>3:z-=2;L=wrap(tx,L7,z,w-76)
        h=int(len(L)*z*1.24)+(72 if label else 34)+22;l=Image.new('RGBA',(w+14,h+14),(0,0,0,0));d=ImageDraw.Draw(l);d.rectangle([10,10,w+10,h+10],fill=INK);d.rectangle([2,2,w,h],fill=bg,outline=INK,width=6);y=24
        if label:d.text((36,58),label,font=F(BG,42),fill=RED,anchor='ls');y=68
        for i,x in enumerate(L):d.text((36,y+z*.98+i*z*1.24),x,font=F(L7,z),fill=INK,anchor='ls')
        s.put(t0,540,cy,l,rise=True)
    def bubble(s,t0,top,tx,hl,th,z=52,w=970):
        """speech bubble, tail towards Jason; idiom turns red when it is said"""
        q='“'+tx+'”';L=wrap(q,L7,z,w-90)
        while len(L)>4:z-=2;L=wrap(q,L7,z,w-90)
        h=int(len(L)*z*1.24)+58;l=Image.new('RGBA',(w+14,h+62),(0,0,0,0));d=ImageDraw.Draw(l);tl=[(300,h-10),(392,h-10),(372,h+46)]
        d.rounded_rectangle([10,10,w+10,h+10],44,fill=INK);d.polygon([(x+8,y+8) for x,y in tl],fill=INK);d.rounded_rectangle([2,2,w,h],44,fill=WHITE,outline=INK,width=6);d.polygon(tl,fill=WHITE);d.line([(300,h-1),(372,h+46),(392,h-1)],fill=INK,width=6,joint='curve');d.rectangle([304,h-14,388,h-4],fill=WHITE)
        full=' '.join(L);a=full.index(hl);b=a+len(hl);c=0;on=s.t>=th-.05
        for i,x in enumerate(L):
            wx=w/2-W_(x,L7,z)/2;y=26+z*1.02+i*z*1.24
            for j,wd in enumerate(x.split(' ')):
                m=full.find(wd,c);r=on and m+len(wd)>a and m<b
                if r:d.rectangle([wx-7,y-z*.86,wx+W_(wd,L7,z)+(13 if m+len(wd)<b and j<len(x.split(' '))-1 else 7),y+z*.24],fill=YEL)
                c=m+len(wd);wx+=W_(wd+' ',L7,z)
            wx=w/2-W_(x,L7,z)/2;c2=sum(len(v)+1 for v in L[:i])
            for wd in x.split(' '):
                r=on and c2+len(wd)>a and c2<b;d.text((wx,y),wd,font=F(L7,z),fill=RED if r else INK,anchor='ls');wx+=W_(wd+' ',L7,z);c2+=len(wd)+1
        s.put(t0,540,top+l.height/2,l,rise=True)
    def chip(s,t0,cx,cy,tx,ico=None,z=50,bg=WHITE,fg=INK,rot=0,strike=None):
        iw=int(z*1.35) if ico else 0;w=int(W_(tx,L7,z))+iw+64;h=int(z*1.75);l=Image.new('RGBA',(w+12,h+12),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle([8,8,w+8,h+8],h//2,fill=INK);d.rounded_rectangle([2,2,w,h],h//2,fill=bg,outline=INK,width=6)
        if ico:l.alpha_composite(icon(ico,int(z*1.15)),(24,int(h/2-z*.57)))
        d.text((32+iw,h/2+z*.36),tx,font=F(L7,z),fill=fg,anchor='ls');s.put(t0,cx,cy,l,rot)
IDI={'i1':(1,['SAVE','THE DAY'],'shield'),'i2':(2,['COME TO','THE RESCUE'],'automobile'),'i3':(3,['RISE TO','THE OCCASION'],'flexed-biceps'),'i4':(4,['ACHILLES','HEEL'],'bullseye'),'i5':(5,['A TRICK UP','YOUR SLEEVE'],'joker'),'i6':(6,['A FORCE TO BE','RECKONED WITH'],'high-voltage'),
'i7':(7,['FIGHTING A','LOSING BATTLE'],'crossed-swords'),'i8':(8,['AGAINST','ALL ODDS'],'trophy'),'i9':(9,['GO DOWN','FIGHTING'],'person-fencing'),'i10':(10,['THE TABLES','HAVE TURNED'],'counterclockwise-arrows-button')}
def title(g,k,t0):
    """big reveal"""
    n,L,ic=IDI[k];g.badge(t0-.1,f'IDIOM {n}/10');z=min(fit(x,BG,176,630) for x in L)
    for i,x in enumerate(L):g.word(t0+i*.12,365,268+i*z*1.02+(176-z)*.5,x,z,mw=660)
    g.ic(t0+.3,898,345,ic,172,rot=-6)
def head(g,k,t0=-99):
    """small running title while the box / bubble is up"""
    g.word(t0,540,150,' '.join(IDI[k][1]),92,mw=960)
def g1(g):
    t=g.t
    if t<52.1:title(g,'i1',49.7)
    elif t<C['i1m']-.1:g.badge(52.2,'IN SUPERHERO FILMS');g.word(52.3,540,265,'AT THE LAST',120);g.word(52.75,540,410,'POSSIBLE MOMENT!',140)
    elif t<60.7:head(g,'i1',C['i1m']);g.box(C['i1m'],385,'to solve a problem just when things are about to go wrong')
    elif t<C['i1e']-.1:
        g.ic(60.8,270,330,'laptop',230)
        if t<63.3:g.word(60.9,730,320,'IMAGINE...',140,mw=600)
        g.word(63.4,730,240,'PRESENTATION',100,mw=600)
        if t>=65.2:g.word(65.3,730,390,'NOT WORKING!',110,RED if 0 else WHITE,mw=600);g.ic(65.3,390,440,'cross-mark',110,False)
    elif t<71.3:head(g,'i1',C['i1e']);g.bubble(C['i1e'],222,"A colleague lends you theirs: they've saved the day.".replace("'",'’'),'saved the day',69.3)
    elif t<C['i2']-.1:g.word(71.4,540,300,'A SIMILAR ONE...',130)
    elif t<C['i2m']-.05:title(g,'i2',C['i2'])
    elif t<C['i2e']-.1:head(g,'i2',C['i2m']);g.box(C['i2m'],370,'to help someone who’s in difficulty')
    else:head(g,'i2',C['i2e']);g.bubble(C['i2e'],222,'My car broke down, but fortunately my friend came to the rescue.','came to the rescue',C['i2e2'])
def g2(g):
    t=g.t
    if t<C['i3']-.1:
        g.word(86.5,540,220,'UNDER PRESSURE',150)
        g.chip(87.9,540,400,'People are relying on you',z=56)
    elif t<C['i3m']-.05:title(g,'i3',C['i3'])
    elif t<C['i3e']-.1:head(g,'i3',C['i3m']);g.box(C['i3m'],385,'to perform well when faced with a challenging situation')
    elif t<107.2:head(g,'i3',C['i3e']);g.bubble(C['i3e'],222,'Despite having very little time to prepare, she rose to the occasion.','rose to the occasion',C['i3e2'])
    else:
        g.ic(107.3,250,335,'briefcase',210);g.word(107.6,700,240,'GREAT FOR',130,mw=620);g.word(108.0,730,385,'WORK ENGLISH',130,mw=560)
        if t>=111.6:g.chip(111.6,540,518,'describe someone’s performance',z=46)
def g3(g):
    t=g.t
    if t<127.2:
        g.word(123.0,540,190,'EVERY HERO HAS A WEAKNESS',100)
        g.chip(124.5,290,370,'Superman',z=58,ico='superhero');g.chip(C['krypt'],780,370,'kryptonite',z=58,ico='gem-stone',bg=(190,255,190));g.word(C['krypt'],532,372,'→',70,WHITE,p=L8) if 0 else None
    elif t<C['i4']-.35:g.badge(127.3,'IN ENGLISH, WE CALL IT...');g.box(128.0,340,'someone’s particular weakness',z=60)
    elif t<C['greek']-2.2:title(g,'i4',C['i4']-.2)
    elif t<138.8:
        g.ic(133.0,250,335,'classical-building',210);g.word(133.3,700,240,'IT COMES FROM',96,WHITE,mw=620);g.word(C['greek'],730,370,'GREEK MYTHOLOGY',130,mw=560)
        if t>=136.5:g.chip(136.9,640,500,'and we still use it today',z=44)
    elif t<C['pw']-.1:head(g,'i4',138.9);g.bubble(138.9,222,'I’m confident speaking English, but pronunciation is my Achilles heel.','my Achilles heel',C['i4e2'])
    else:
        g.word(C['pw'],540,150,'MY ACHILLES HEEL?',100)
        def pw():
            l=Image.new('RGBA',(874,320),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle([10,10,870,316],24,fill=INK);d.rounded_rectangle([2,2,860,306],24,fill=WHITE,outline=INK,width=6);d.text((44,72),'Password',font=F(L7,44),fill=(95,95,95),anchor='ls');d.rounded_rectangle([40,94,822,196],16,outline=INK,width=5);l.alpha_composite(icon('locked',64),(736,112));n=int(cl((t-146.7)/1.2)*11);d.text((66,164),'password123'[:n],font=F(L7,62),fill=INK,anchor='ls')
            u=cl((t-150.6)/.35)
            if u>0:d.line([(56,146),(56+(W_('password123',L7,62)+20)*u,146)],fill=RED,width=11)
            if t>=151.1:l.alpha_composite(icon('cross-mark',58),(42,222));d.text((116,270),'Not a security strategy!',font=F(L7,48),fill=RED,anchor='ls')
            elif t>=C['pw2']:d.text((44,268),'the same one for everything...',font=F(L7,46),fill=(95,95,95),anchor='ls')
            return l
        g.put(C['pw']+.4,540,390,pw())
def g4(g):
    t=g.t
    if t<C['i5m']-.05:title(g,'i5',C['i5'])
    elif t<C['i5e']-.1:head(g,'i5',C['i5m']);g.box(C['i5m'],385,'a secret plan or advantage that other people don’t know about')
    elif t<171.8:
        g.badge(C['i5e'],'IMAGINE...');g.word(165.4,540,250,'A NEGOTIATION',140);g.ic(167.6,235,440,'grimacing-face',130,False);g.chip(167.6,620,440,'It’s not going well',z=58)
    elif t<C['i5e3']-.1:head(g,'i5',171.8);g.bubble(171.8,222,'Don’t worry, I’ve got a trick up my sleeve.','a trick up my sleeve',173.6,z=60)
    else:g.ic(C['i5e3'],240,335,'light-bulb',210);g.word(176.7,730,225,'ANOTHER OPTION',130,mw=560);g.word(178.3,730,365,'NOT REVEALED YET',110,WHITE,mw=560);g.ic(178.5,980,480,'locked',96,False)
def g5(g):
    t=g.t
    if t<C['i6']-.15:g.badge(182.8,'IMAGINE SOMEONE...');g.box(182.9,350,'so powerful or capable that you simply cannot underestimate them',label=None,z=58)
    elif t<C['likeme']-.05:title(g,'i6',C['i6'])
    elif t<C['doom']-.15:g.ic(C['likeme'],250,335,'smiling-face-with-sunglasses',220);g.word(C['likeme'],700,300,'LIKE ME!',190,mw=620)
    elif t<195.0:g.ic(C['doom'],250,335,'supervillain',220);g.word(C['doom'],730,250,'DOCTOR DOOM',150,mw=560);g.word(193.6,700,400,'PERFECT EXAMPLE',96,WHITE,mw=620)
    elif t<C['i6e']-.1:
        g.word(195.2,540,175,'ALSO USE IT FOR...',110);g.chip(197.2,280,340,'Business',ico='briefcase',z=56);g.chip(197.9,800,340,'Sport',ico='trophy',z=56);g.chip(199.2,540,480,'Politics',ico='classical-building',z=56)
    elif t<205.7:head(g,'i6',C['i6e']);g.bubble(C['i6e'],215,'Since entering the European market, the company has become a force to be reckoned with.','a force to be reckoned with',203.6,z=50)
    else:g.word(205.9,540,170,'MORE EXPRESSIVE THAN...',104);g.chip(210.7,300,330,'powerful',z=60);g.chip(211.7,770,330,'influential',z=60)
def cards(g,L,y=350):
    for i,(t0,a,b,bg) in enumerate(L):
        def f():
            w,h=500,330;l=Image.new('RGBA',(w+12,h+12),(0,0,0,0));d=ImageDraw.Draw(l);d.rectangle([10,10,w+10,h+10],fill=INK);d.rectangle([2,2,w,h],fill=bg,outline=INK,width=6);z=min(fit(x,BG,84,w-50) for x in a)
            for j,x in enumerate(a):out(d,w/2,86+j*z*1.05,x,BG,z,YEL,sw=6,sh=4)
            y0=218
            for j,x in enumerate(b):d.text((w/2,y0+j*50+18),x,font=F(L7,fit(x,L7,42,w-40)),fill=WHITE,anchor='ms')
            return l
        g.put(t0,282+i*516,y,f(),rot=1.5 if i==0 else -1.5)
def g6(g):
    t=g.t
    if t<C['i7']-.1:g.badge(221.1,'HAVE YOU EVER...');g.box(221.1,350,'continued doing something, knowing you’re probably not going to succeed?',label=None,z=54)
    elif t<C['i7e']-.1:title(g,'i7',C['i7'])
    elif t<C['inbox']-.1:head(g,'i7',C['i7e']);g.bubble(C['i7e'],222,'I’m fighting a losing battle trying to keep my inbox empty.','fighting a losing battle',230.0)
    elif t<C['i8p']-.1:
        g.ic(C['inbox'],215,320,'e-mail',200);g.word(235.0,690,200,'DELETED 10',130,mw=640);g.word(C['inbox2'],690,350,'RECEIVED 12',150,(255,120,96),mw=660)
        if t>=C['brill']:g.chip(C['brill'],620,500,'Brilliant system.',z=52,rot=-2)
    elif t<C['i8']-.1:g.word(C['i8p'],540,190,'BUT SOMETIMES...',110,WHITE);g.word(242.7,540,370,'PEOPLE SUCCEED!',160)
    elif t<C['i8e']-.05:title(g,'i8',C['i8'])
    elif t<C['i8m']-.1:head(g,'i8',C['i8e']);g.bubble(C['i8e'],222,'Against all odds, the team managed to win the championship.','Against all odds',C['i8e'])
    else:cards(g,[(C['i8m'],['LOSING','BATTLE'],['probably won’t','succeed'],(176,44,16)),(254.4,['AGAINST','ALL ODDS'],['succeeded, but it was','very unlikely'],(24,120,60))])
def g7(g):
    t=g.t
    if t<C['i9m']-.1:
        cards(g,[(259.8,['FIGHTING A','LOSING BATTLE'],['you probably','won’t succeed'],(176,44,16)),(C['i9'],['GO DOWN','FIGHTING'],['you never','give up'],(18,62,170))],y=370)
        g.word(259.9,540,150,'SPOT THE DIFFERENCE',84,WHITE)
    elif t<266.6:title(g,'i9',C['i9m'])
    elif t<C['i9e']-.1:head(g,'i9',266.7);g.box(266.7,385,'to keep trying and not give up, even if you eventually lose')
    else:head(g,'i9',C['i9e']);g.bubble(C['i9e'],215,'They were unlikely to win, but they were determined to go down fighting.','go down fighting',C['i9e2'])
def g8(g):
    t=g.t
    if t<C['i10m']-.1:title(g,'i10',C['i10'])
    elif t<290.8:
        sw=ease((t-287.9)/.9);g.word(282.7,540,150,'WHO’S WINNING?' if t<287.8 else 'NOW LOOK!',100)
        l=Image.new('RGBA',(980,330),(0,0,0,0));d=ImageDraw.Draw(l);a=ease((t-283.0)/.7)
        for i,(n,p,c) in enumerate((('THEM',.86-.62*sw,(226,38,42)),('YOU',.24+.62*sw,(46,160,80)))):
            y=20+i*150;d.rounded_rectangle([238,y+8,978,y+118],20,fill=INK);d.rounded_rectangle([230,y,970,y+110],20,fill=(245,245,245),outline=INK,width=6);d.rounded_rectangle([236,y+6,236+max(40,728*p*a),y+104],16,fill=c);out(d,110,y+86,n,BG,92,YEL if (i==0)==(sw<.5) else WHITE,sw=7,sh=5)
        i=0 if sw<.5 else 1;l.alpha_composite(icon('trophy',84),(int(236+728*(.86 if i==0 else .24+.62*sw)*a)-104 if a>.4 else 2000 if 0 else 250,20+i*150+14));g.put(282.9,540,385,l)
    elif t<C['i10e']-.05:title(g,'i10',290.9)
    elif t<C['i10u']-.1:head(g,'i10',C['i10e']);g.bubble(C['i10e'],210,'Our competitors used to dominate the market, but since launching our new product, the tables have turned.','the tables have turned',C['i10e2'],z=48)
    else:
        g.badge(302.3,'USE IT WHEN...');g.word(303.9,540,250,'A SITUATION IS',100,WHITE);g.word(305.3,540,385,'REVERSED!',170);
        if t>=307.0:g.chip(307.0,540,520,'power or advantage changes',z=46)
Q=[(C['q1'],'Someone is extremely talented, but has one particular weakness.',C['q1a'],'ACHILLES HEEL'),(C['q2'],'You’re in a difficult negotiation, but you have a secret strategy.',C['q2a'],'A TRICK UP YOUR SLEEVE'),(C['q3'],'Nobody expects you to succeed, but somehow you manage it.',C['q3a'],'AGAINST ALL ODDS')]
def g9(g,hold=None):
    t=g.t
    if t<C['q1']-.1:
        g.ic(312.6,235,335,'brain',220);g.word(312.6,700,235,'QUIZ TIME!',170,mw=640);g.word(313.2,700,385,'CAN YOU REMEMBER?',96,WHITE,mw=640);return
    if t>=C['score']-.1:g.word(C['score'],540,215,'HOW MANY DID YOU GET?',116);g.word(C['score']+.5,540,410,'? / 3',210,WHITE);return
    i=max(j for j in range(3) if t>=Q[j][0]-.1);t0,q,ta,a=Q[i];an=hold is None and t>=ta-.12
    g.badge(t0-.1,f'QUESTION {i+1}/3',bg=YEL,fg=INK)
    g.box(t0,272,q,label=None,z=50)
    if an:
        z=fit(a,BG,118,820);w=W_(a,BG,z);g.word(ta-.1,500,470,a,z,(130,255,150),mw=840);g.ic(ta+.05,500+w/2+72,468,'check-mark-button',92,False)
    elif hold is not None:
        n=3-int(hold);f=hold%1;b=burst(300,230).copy();d=ImageDraw.Draw(b);z=int(170*(1.2-.2*ease(f/.25)));out(d,150,115+z*.36,str(n),BG,z,RED,sw=8,sh=5);g.put(-9,540,474,b,rot=3 if n%2 else -3);g.word(-9,250,474,'THINK!',84,WHITE);g.ic(-9,830,474,'thinking-face',120,False)
    else:
        tq=(C['q1q'],C['q2']+4.6,C['q3']+2.6)[i]
        if t>=tq:g.word(tq,540,470,'WHICH IDIOM?',120)
GF={1:g1,2:g2,3:g3,4:g4,5:g5,6:g6,7:g7,8:g8,9:g9}
HOOK={1:['Superhero English','you’ll actually use'],2:['Use this idiom','at work'],3:['Every hero','has a weakness'],4:['What does this idiom','really mean?'],5:['Describe someone','powerful like a native'],6:['Two idioms','people mix up'],7:['Never give up,','in English'],8:['The idiom for','a plot twist'],9:['Can you get','all 3 right?']}
CTA={1:('NEXT: IDIOM 3/10','Follow for the next idiom'),2:('NEXT: THE VILLAINS','Follow for idiom 4/10'),3:('NEXT: IDIOM 5/10','Follow for the next idiom'),4:('NEXT: IDIOM 6/10','Follow for the next idiom'),5:('NEXT: IDIOMS 7 & 8','Follow for more idioms'),6:('NEXT: IDIOM 9/10','Follow for the next idiom'),7:('NEXT: IDIOM 10/10','Follow for the last one'),8:('NEXT: THE QUIZ','Follow to test yourself'),9:('COMMENT YOUR SCORE!','Full lesson on YouTube')}
# speed lines round the edge when an idiom lands
TL={1:[49.7,C['i2']],2:[C['i3']],3:[C['i4']-.2],4:[C['i5']],5:[C['i6']],6:[C['i7'],C['i8']],7:[C['i9m']],8:[C['i10'],290.9],9:[C['q1a'],C['q2a'],C['q3a']]}
@lru_cache(None)
def lines(v):
    im=Image.new('RGBA',(TW,TH),(0,0,0,0));d=ImageDraw.Draw(im)
    for i in range(70):
        a=(i+v*.5)/70*math.tau+((i*53)%11)*.012;w=.010+((i*29)%7)*.0028;x=math.cos(a);y=math.sin(a);r=1/max(abs(x)/540,abs(y)/960)*(.80+((i*41)%9)*.022);R=1500
        d.polygon([(540+math.cos(a-w)*R,960+math.sin(a-w)*R),(540+x*r,960+y*r),(540+math.cos(a+w)*R,960+math.sin(a+w)*R)],fill=(YEL if i%6==0 else WHITE)+(215,))
    return im
@lru_cache(None)
def hookcard(k):
    L=HOOK[k];z=[fit(x.upper(),BG,176 if i else 132,900) for i,x in enumerate(L)];h=int(z[0]*1.08+z[1]*1.08)+70;l=Image.new('RGBA',(1000,h+16),(0,0,0,0));d=ImageDraw.Draw(l);d.rectangle([14,14,998,h+14],fill=INK);d.rectangle([2,2,986,h],fill=YEL,outline=INK,width=9)
    y=34+z[0]*.86;d.text((494,y),L[0].upper(),font=F(BG,z[0]),fill=INK,anchor='ms');out(d,494,y+z[1]*1.04,L[1].upper(),BG,z[1],RED if 0 else WHITE,sw=9,sh=6);return l.rotate(2,expand=True,resample=Image.BICUBIC)
def overlay(k,t,ta,hold=None,tail=None):
    g=G(t)
    if tail is not None:
        a,b=CTA[k];g.t=tail;g.word(0,540,245,a,150);g.chip(.25,540,425,b,z=54,bg=RED,fg=WHITE,rot=1);return g.im
    u=t-ta
    if hold is None and u<2.55:
        l=hookcard(k);a=min(1,(2.55-u)/.15)
        if a<1:l=l.copy();l.putalpha(l.split()[3].point(lambda v:int(v*a)))
        g.im.alpha_composite(l,(int(540-l.width/2),int(335-l.height/2)));return g.im
    g9(g,hold) if k==9 else GF[k](g);return g.im
CAPS=[c for c in D['caps']]
@lru_cache(4)
def caplayout(ci):
    ws=[w['w'].replace("'",'’') for w in CAPS[ci]];z=60;f=lambda L,z:W_(' '.join(L),L7,z);best=[ws]
    if f(ws,z)>900:
        j=min(range(1,len(ws)),key=lambda j:max(f(ws[:j],z),f(ws[j:],z)));best=[ws[:j],ws[j:]]
        while max(f(L,z) for L in best)>900:z-=2
    return best,z,[f(L,z) for L in best]
def caption(im,t,ta,tb):
    ci=-1
    for i,c in enumerate(CAPS):
        n=CAPS[i+1] if i+1<len(CAPS) else None;e=min(n[0]['s']-.08 if n else 1e9,c[-1]['e']+.8)
        if c[0]['s']-.08<=t<e and c[0]['s']<tb-.05 and c[-1]['e']>ta+.05:ci=i
    if ci<0:return
    L,z,WD=caplayout(ci);h=int(len(L)*z*1.26)+34;w=max(WD)+72;l=Image.new('RGBA',(TW,h+4),(0,0,0,0));d=ImageDraw.Draw(l);d.rounded_rectangle([540-w/2,0,540+w/2,h],24,fill=(12,14,28,225));q=0
    for i,row in enumerate(L):
        x=540-WD[i]/2;y=17+z*.98+i*z*1.26
        for tx in row:
            wd=CAPS[ci][q];d.text((x,y),tx,font=F(L7,z),fill=YEL if wd['s']-.03<=t<wd['e']+.05 else WHITE,anchor='ls');x+=W_(tx+' ',L7,z);q+=1
    im.alpha_composite(l,(0,int(capy(ci,h)-h/2)))
# ---------- camera: follows the head gently, new framing at cuts ----------
TR={k:np.array(v) for k,v in json.load(open(B+'p3/track.json')).items()}
def smooth(x,n):
    if n<3 or len(x)<3:return x
    n=min(n,len(x)//2*2-1)|1;k=np.hanning(n+2)[1:-1];k/=k.sum();return np.convolve(np.pad(x,n//2,'edge'),k,'valid')[:len(x)]
def cam_build():
    CAMF=np.zeros((D['N'],3));o=0;zi=0;since=-999;ZS=[1.0,1.10,1.03,1.16]
    for i,(sk,a,b) in enumerate(K):
        n=b-a;T=TR[sk];q=T[(T[:,0]>=a/30-.4)&(T[:,0]<=b/30+.4)]
        if i and (o-since)/30>2.4 or (i and (sk!=K[i-1][0] or (a-K[i-1][2])/30>2.5)):zi=(zi+1)%4;since=o
        if len(q)<1:CAMF[o:o+n]=CAMF[o-1] if o else (1,1900,200);o+=n;continue
        med=lambda c,r:np.array([np.median(q[max(0,j-r):j+r+1,c]) for j in range(len(q))]);f=np.arange(a,b)/30
        cx=smooth(np.interp(f,q[:,0],med(1,3)),45);mt=med(2,1);mt=np.array([mt[max(0,j-1):j+2].min() for j in range(len(mt))]);tp=smooth(np.interp(f,q[:,0],mt),29)-92;fw=smooth(np.interp(f,q[:,0],med(3,6)),75)
        hh=q[:,4]-(q[:,2]-92);g_=(q[:,4]>0)&(hh>480)&(hh<1500);hh=np.where(g_,hh,np.nan);md=np.nanmedian(hh) if g_.any() else 660;hh=np.where(g_,hh,md);hm=np.array([np.max(hh[max(0,j-2):j+3]) if len(hh)<5 else np.sort(hh[max(0,j-3):j+4])[-2] for j in range(len(hh))]);hd=smooth(np.interp(f,q[:,0],hm),45);size=np.clip((690/np.clip(hd,560,1500))**.85,.55,1.05);sp=max(1,round(n/30/6.5));z=np.zeros(n)
        for j in range(sp):
            n0,n1=round(n*j/sp),round(n*(j+1)/sp);z[n0:n1]=ZS[(zi+j)%4]*(1+.028*np.arange(n1-n0)/(n1-n0))
        zi=(zi+sp-1)%4
        if sp>1:z=smooth(z,47);since=o+n0
        CAMF[o:o+n]=np.stack([.93*z*size,cx,np.maximum(tp,0)],1);o+=n
    return CAMF
CAMF=cam_build();SRC=[(k,f) for k,a,b in K for f in range(a,b)]
def chin(f):
    s,cx,tp=CAMF[f];s=max(s,1330/(2160-tp));k,sf=SRC[f];T=TR[k];q=T[np.argmin(abs(T[:,0]-sf/30))];hh=q[4]-(q[2]-92);return 600+(q[4]-tp)*s if abs(q[0]-sf/30)<.3 and 480<hh<1300 else 0
@lru_cache(None)
def capy(ci,h):
    """one height per caption: normally the chest, lower if he leans in while it is up"""
    c=CAPS[ci];v=sorted(chin(f) for f in range(max(0,int(c[0]['s']*30)-2),min(D['N'],int(c[-1]['e']*30)+6),4));return int(min(1610,max(CAPY,v[-2 if len(v)>4 else -1]+22+h/2)))

yy=np.arange(TH,dtype=np.float32);BM=np.clip((560-yy[:570])/120,0,1)[:,None,None].astype(np.float32);DK=(1-.50*np.clip((600-yy)/330,0,1))*(1-.22*np.clip((yy-1560)/360,0,1));DK=DK[:,None,None].astype(np.float32)
@lru_cache(None)
def tone(k):
    """halftone ink that fades down to nothing at the hairline: alpha map"""
    Y,X=np.mgrid[0:600,0:TW].astype(np.float32);p=30;row=np.floor(Y/p);xo=X+(row%2)*p/2;dx=(xo%p)-p/2;dy=(Y%p)-p/2;r=p*.70*np.clip(1-(row+.5)*p/560,0,1)**.8;a=np.clip(r-np.hypot(dx,dy)+.5,0,1)*.62;return a[...,None],np.array(THEME[k][::-1],np.float32)
CX0,CW=760,2560
PL=dict(np.load(B+'p3/plate.npz'))
def plate(f):k,s=SRC[f];return PL[k+('1' if s/30>(130.6 if k=='A' else 103.7) else '0')]
def cut(fr,pl):
    """columns where his hair is cut off by the top of the original frame (source px in the crop) or None"""
    d=np.abs(fr[2:8].astype(np.float32).mean(0)-pl[2:8].astype(np.float32).mean(0)).sum(1);d=cv2.blur(d[None],(9,1))[0]>42;d=cv2.morphologyEx(d.astype(np.uint8)[None],cv2.MORPH_CLOSE,np.ones((1,121),np.uint8))[0]
    e=np.flatnonzero(np.diff(np.r_[0,d,0]));
    if not len(e):return None
    r=e.reshape(-1,2);l,q=r[np.argmax(r[:,1]-r[:,0])];return (float(l),float(q)) if q-l>50 else None
def shot(fr,s,cx,tp,k,pl):
    s=max(s,1330/(2160-tp));y0=600-tp*s;x0=min(0,max(TW-CW*s,540-(cx-CX0)*s));f=cv2.warpAffine(fr,np.float32([[s,0,x0],[0,s,y0]]),(TW,TH),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    f=(f-128)*1.03+129;N=int(y0)+2
    if N>2:
        # above the original frame: the empty background mirrored, melting into blur
        p=cv2.warpAffine(pl,np.float32([[s,0,x0],[0,s,0]]),(TW,max(8,int(46*s))),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);p=(p-128)*1.03+129
        m=f[:760].copy();a,b=240,840;w=np.linspace(0,1,b-a,dtype=np.float32)[None,:,None];m[N:760,a:b]=m[N:760,a-50:a].mean(1,keepdims=True)*(1-w)+m[N:760,b:b+50].mean(1,keepdims=True)*w
        n=min(N,760);src=m[N:N+170] if N+60<760 else m[-60:];L=max(1,len(src));idx=np.abs((np.arange(n)[::-1]+L)%(2*L)-L).clip(0,L-1);m[:n]=src[idx]
        q=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(108,76),interpolation=cv2.INTER_AREA),(0,0),7),(TW,760),interpolation=cv2.INTER_CUBIC)
        # just above the edge keep the true background colours, so there is no step
        h_=len(p);top=p[np.abs((np.arange(n)[::-1]+h_)%(2*h_)-h_).clip(0,h_-1)];u=np.clip((N-np.arange(n))/150,0,1)[:,None,None];u=u*u*(3-2*u);c=cut(fr,pl);hair=None
        if c:
            l,r=c[0]*s+x0,c[1]*s+x0;rx=(r-l)/2;H_=int(min(rx*.2,36))
            if H_>3 and N-H_>0:
                Y=np.arange(H_,dtype=np.float32)[:,None]+.5;X=np.arange(TW,dtype=np.float32)[None];al=np.clip((1-(((X-(l+r)/2)/rx)**2+(Y/H_)**2))*H_*.55,0,1)[::-1];hair=(al[...,None],cv2.resize(f[N+1:N+10][::-1].copy(),(TW,H_),interpolation=cv2.INTER_CUBIC))
        f[:n]=top*(1-u)+q[:n]*u
        if hair:a_,t_=hair;H_=len(a_);f[N-H_:N]=f[N-H_:N]*(1-a_)+t_*a_
    f*=DK;a,c=tone(k);f[:600]=f[:600]*(1-a)+c*a;return np.clip(f,0,255).astype(np.uint8)
def comp(base,ov,k,t=None,ta=0,tb=0,cap=True):
    im=Image.fromarray(base[...,::-1]).convert('RGBA')
    if t is not None and t-ta>2.5:
        for x in TL[k]:
            u=t-x
            if 0<=u<.55:
                l=lines(int(t*15)%2);a=(1-cl((u-.25)/.3));l=l if a==1 else Image.merge('RGBA',(*l.split()[:3],l.split()[3].point(lambda v:int(v*a))));im.alpha_composite(l)
    im.alpha_composite(ov)
    if cap:caption(im,t,ta,tb)
    return im.convert('RGB').tobytes()
def rd(k,f,n):return ['ffmpeg','-v','error','-threads','2','-ss',f'{f/30:.4f}','-i',B+f'dl/{k}.mp4','-frames:v',str(n),'-an','-vf',f'crop={CW}:2160:{CX0}:0,hqdn3d=1.2:1.2:5:5','-f','rawvideo','-pix_fmt','bgr24','-']
SZ=CW*2160*3
def still(k,t,hold=None,tail=None):
    c=TT[k-1];ta,tb=c['a']/30,c['b']/30;f=min(D['N']-1,int(t*30));r=subprocess.run(rd(*SRC[f],1),capture_output=True).stdout;b=shot(np.frombuffer(r,np.uint8).reshape(2160,CW,3),*CAMF[f],k,plate(f));cp=hold is None and tail is None
    return Image.frombytes('RGB',(TW,TH),comp(b,overlay(k,t,ta,hold,tail),k,t if cp else None,ta,tb,cp))
def render(k):
    c=TT[k-1];A,Z=c['a'],c['b'];ta,tb=A/30,Z/30
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','unsharp=5:5:0.3','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','2',f'v{k}.mp4'],stdin=subprocess.PIPE);o=0;last=lc=None
    for sk,a,b in K:
        s,e=max(A,o),min(Z,o+b-a)
        if s<e:
            p=subprocess.Popen(rd(sk,a+s-o,e-s),stdout=subprocess.PIPE,bufsize=SZ)
            for i in range(s,e):
                r=p.stdout.read(SZ)
                if i in H and k==9:
                    for j in range(HL):enc.stdin.write(comp(shot(last,lc[0]*(1+.04*j/HL),*lc[1:],k,pl),overlay(k,(i-1)/30,ta,hold=j/30),k,cap=False))
                if len(r)==SZ:last=np.frombuffer(r,np.uint8).reshape(2160,CW,3)
                lc=CAMF[i];pl=plate(i);enc.stdin.write(comp(shot(last,*lc,k,pl),overlay(k,i/30,ta),k,i/30,ta,tb))
            p.stdout.close();p.wait()
        o+=b-a
    for j in range(TAIL):enc.stdin.write(comp(shot(last,lc[0]*(1+.03*j/TAIL),*lc[1:],k,pl),overlay(k,tb,ta,tail=j/30),k,cap=False))
    enc.stdin.close();enc.wait();print('done',k,flush=True)
def one(q):
    k=int(q[0]);t=q[1]
    if t[0]=='h':return still(k,H[int(t[1])]/30-.02,hold=float(q[2]))
    if t[0]=='e':return still(k,TT[k-1]['b']/30-.05,tail=float(t[1:]))
    return still(k,float(t))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='prev':
        import multiprocessing as mp
        with mp.get_context('fork').Pool(4) as ex:R=ex.map(one,[x.split(':') for x in a[2:]])
        n=8;M=Image.new('RGB',(n*250,math.ceil(len(R)/n)*444))
        for i,r in enumerate(R):M.paste(r.resize((250,444),Image.LANCZOS),((i%n)*250,(i//n)*444))
        M.save(a[1],quality=88)
    else:
        for k in a:render(int(k))
