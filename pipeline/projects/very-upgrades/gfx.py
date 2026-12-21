import json,math,subprocess,sys,re,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/tmp/claude-0/s/749570254930/scratchpad/v14/p/';FPS=30;W,H=2560,1440
D=json.load(open(R+'edl.json'));NF=D['NF'];WD=D['words'];IT=D['items'];ST=D['starts']
ZS=json.load(open(R+'zooms.json'))
F=lambda p,s:ImageFont.truetype(p,s)
SER='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf';SERI='/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf'
INB='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf';INS='/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf';MONO='/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
import os
if not os.path.exists(MONO): MONO='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
RED=(230,40,52);GOLD=(255,196,64);WHITE=(246,246,246);GREY=(150,150,158);INK=(12,12,16);GREEN=(70,220,130)
D0=ImageDraw.Draw(Image.new('RGBA',(8,8)))
def clamp(x):return min(max(x,0),1)
def ease(x):x=clamp(x);return 1-(1-x)**3
def eback(x):x=clamp(x);c=1.70158;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def wrap(s,f,mw):
    out=[];cur=''
    for w in s.split():
        t=(cur+' '+w).strip()
        if D0.textlength(t,font=f)>mw and cur: out.append(cur);cur=w
        else: cur=t
    return out+[cur]
txt=[re.sub(r"[^a-z0-9']","",w['w'].lower()) for w in WD]
def T(ph,after=0,src=None):
    for alt in ph.split('|'):
        try: return T1(alt,after,src)
        except Exception: pass
    raise Exception('nf '+ph+' '+str(after))
def T1(ph,after=0,src=None):
    p=ph.lower().split()
    for i in range(len(WD)-len(p)+1):
        if WD[i]['s']>=after and (src is None or WD[i]['src']==src) and all(txt[i+k].startswith(p[k]) for k in range(len(p))): return WD[i]['s']
    raise Exception('nf '+ph+' '+str(after))
# per-frame source/zoom
FSRC=np.zeros(NF,int);FZ=np.ones(NF)
for it,z in zip(IT,ZS):
    f0=round(it['o']*FPS);FSRC[f0:f0+it['n']]=it['src'];FZ[f0:f0+it['n']]=z
AX,AY=0.45,0.30
TSW=None
_c4=[it for it in IT if it['src']==4 and 'hold' not in it]
for it in _c4:
    if it['b']>202.9: TSW=it['o']+max(0,202.9-it['a']);break
def rect(src_rect,z):
    w=3840/z;h=2160/z;x0=AX*(3840-w);y0=AY*(2160-h);s=2560/w
    x1,y1,x2,y2=src_rect;return ((x1-x0)*s,(y1-y0)*s,(x2-x0)*s,(y2-y0)*s)
SCR={'main':(2150,559,3410,1311),'L':(230,581,1029,1188),'R':(2826,581,3640,1188)}
# ---------- data ----------
UP=[('tired','exhausted','extremely tired',"I've been working all day. I'm absolutely exhausted.",'working all day'),
('hungry','starving','very hungry (informal)',"I haven't eaten since breakfast. I'm starving.",'eaten since'),
('happy','delighted','very pleased, especially about good news',"I'm delighted to hear that you've got the job.",'delighted to hear'),
('angry','furious','extremely angry',"She was furious when she discovered that someone had damaged her car.",'she was furious'),
('cold','freezing','extremely cold',"It's absolutely freezing outside.",'absolutely freezing'),
('important','crucial','extremely important',"Meeting the deadline is crucial to the success of the project.",'meeting the deadline'),
('big','enormous','extremely large',"The company has experienced enormous growth over the past year.",'company has experienced'),
('good','excellent','extremely good',"You've done an excellent job with that presentation.",'done an excellent'),
('bad','awful','extremely bad or unpleasant',"The service at the restaurant was absolutely awful.",'service at'),
('interesting','fascinating','extremely interesting',"I found the discussion about artificial intelligence fascinating.",'found the discussion')]
NUMW=['one|1','two|2','three|3','four|4','five|5','six|6','seven|7','eight|8','nine|9','10|ten']
EV=[]  # per upgrade: tn,tw,tex,tend
for k,(old,new,mean,ex,exph) in enumerate(UP):
    src=2 if k<5 else 3
    tn=T('|'.join('number '+x for x in NUMW[k].split('|')),ST[str(src)],src)
    tw=T(new,tn,src);te=T(exph,tw,src)
    EV.append([tn,tw,te,None])
for k in range(10):
    nxt=EV[k+1][0] if k<9 and k!=4 else None
    EV[k][3]=nxt-0.2 if nxt else (T('now think',EV[k][0],2)-0.1 if k==4 else T('now here',EV[k][0],3)-0.1)
NOTES={0:(T('notice',EV[0][0]),'absolutely exhausted +','very exhausted -'),1:(T('am i actually',EV[1][0]),'Am I actually starving?','No. Just thinking about lunch!'),
 3:(T('be careful',EV[3][0]),'Only slightly annoyed?','"Furious" might be too strong'),8:(T('in a formal',EV[8][0]),'In a formal situation:','"extremely disappointing"')}
Q=[('After working for 12 hours, I\'m','very tired.'),('I haven\'t eaten since breakfast. I\'m','very hungry.'),('I\'m','very happy that you passed your exam.'),('He was','very angry about the decision.'),('It\'s','very cold this morning.'),
 ('Meeting this deadline is','very important.'),('The company has made a','very big investment.'),('That was a','very good presentation.'),('The weather was','very bad.'),('I thought the documentary was','very interesting.')]
HOLDS=[h['o'] for h in D['holds']];HN=[h['n']/FPS for h in D['holds']]
QT=[];a=ST['4']
for k in range(10):
    tq=T('|'.join('number '+x for x in NUMW[k].split('|')),a,4) if k<9 else T('finally',a,4);ta=T('the answer',tq,4);QT.append((tq,ta));a=ta
# ---------- drawing helpers ----------
def mark(d,x,y,s,ok,col=None):
    col=col or (GREEN if ok else RED);w=max(3,int(s*0.2))
    if ok: d.line([(x,y+s*0.55),(x+s*0.36,y+s*0.9),(x+s,y+s*0.1)],fill=col,width=w,joint='curve')
    else: d.line([(x,y+s*0.1),(x+s*0.85,y+s*0.95)],fill=col,width=w);d.line([(x+s*0.85,y+s*0.1),(x,y+s*0.95)],fill=col,width=w)
def glass(w,h,r=26):
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],r,fill=(10,10,14,236));return im,d
def tri(d,x,y,s,col):d.polygon([(x,y-s),(x+s*1.4,y),(x,y+s)],fill=col)
def screen_main(t,w,h):
    """content for scene 2/3 right screen at size w x h; returns RGBA or None"""
    im,d=glass(w,h,int(h*0.04));u=h/500
    src=2 if t<ST['3'] else 3
    first=0 if src==2 else 5;k=None
    for i in range(first,first+5):
        if EV[i][0]-0.1<=t<EV[i][3]+0.15: k=i
    if k is None:
        # title / reflection states
        if src==2 and t<EV[0][0]: title=('EVERYDAY ENGLISH','UPGRADES 1–5')
        elif src==3 and t<EV[5][0]: title=('PROFESSIONAL ENGLISH','UPGRADES 6–10')
        elif src==2: title=('YOUR TURN','When did you last feel exhausted, starving or delighted?')
        else: title=('REMEMBER','More precise English often IS better English.')
        f1=F(INB,int(34*u));d.text((w/2,h*0.30),title[0],font=f1,fill=GOLD,anchor='mm')
        f2=F(SER,int(52*u));ls=wrap(title[1],f2,w*0.82)
        for j,l in enumerate(ls): d.text((w/2,h*0.48+j*62*u),l,font=f2,fill=WHITE,anchor='mm')
        return im
    tn,tw,te,tend=EV[k];old,new,mean,ex,_=UP[k]
    fh=F(INB,int(28*u));d.text((44*u,30*u),f'UPGRADE {k+1:02d} / 10',font=fh,fill=GOLD)
    for i in range(10): d.rounded_rectangle([w-44*u-(10-i)*24*u,34*u,w-44*u-(10-i)*24*u+17*u,54*u],4*u,fill=(GOLD if i<=k else (60,60,66)))
    fo=F(SER,int(60*u));ot='very '+old;ow=d.textlength(ot,font=fo)
    a=clamp((t-tn)/0.25)
    d.text((44*u,72*u),ot,font=fo,fill=(GREY if t>=tw-0.15 else WHITE)+(int(255*a),))
    if t>=tw-0.15:
        s_=ease((t-tw+0.15)/0.35);d.line([44*u,72*u+36*u,44*u+ow*s_,72*u+36*u],fill=RED,width=int(7*u))
        p=ease((t-tw)/0.8);sz=int(112*u);fn=F(INB,sz);NC=(170,226,255) if new=='freezing' else GOLD
        while d.textlength(new.upper(),font=fn)>w-90*u: sz-=4;fn=F(INB,sz)
        sc=0.85+0.15*eback((t-tw)/0.35)
        tmp=Image.new('RGBA',(int(w),int(150*u)),(0,0,0,0));td=ImageDraw.Draw(tmp);td.text((0,0),new.upper(),font=fn,fill=NC)
        if sc!=1: tmp=tmp.resize((int(tmp.width*sc),int(tmp.height*sc)),Image.BILINEAR)
        tmp.putalpha(tmp.split()[3].point(lambda v:int(v*clamp((t-tw)/0.15))));im.alpha_composite(tmp,(int(44*u),int(132*u)))
        fm=F(SERI,int(46*u))
        while d.textlength('= '+mean,font=fm)>w-80*u: fm=F(SERI,fm.size-2)
        d.text((44*u,250*u),'= '+mean,font=fm,fill=WHITE)
        bx=44*u;by=316*u;bw=w-88*u
        d.rounded_rectangle([bx,by,bx+bw,by+8*u],4*u,fill=(50,50,56));d.rounded_rectangle([bx,by,bx+max(8*u,bw*p),by+8*u],4*u,fill=(NC if p<1 else GREEN))
        if k==0:
            q=ease((t-tw-0.2)/2.4);lv=1-0.96*q;x0=w-210*u;y0=84*u;col=GREEN if lv>0.5 else (GOLD if lv>0.22 else RED)
            d.rounded_rectangle([x0,y0,x0+150*u,y0+62*u],10*u,outline=WHITE,width=int(5*u));d.rectangle([x0+152*u,y0+18*u,x0+162*u,y0+44*u],fill=WHITE)
            if lv>0.1 or int(t*3)%2==0: d.rounded_rectangle([x0+10*u,y0+10*u,x0+10*u+max(8*u,130*u*lv),y0+52*u],5*u,fill=col)
    if t>=te-0.1:
        a=clamp((t-te+0.1)/0.3);sz=int(50*u);fe=F(SER,sz);ls=wrap('“'+ex+'”',fe,w-80*u)
        while len(ls)*sz*1.12>(h-340*u-14*u): sz-=2;fe=F(SER,sz);ls=wrap('“'+ex+'”',fe,w-80*u)
        y=340*u
        for j,l in enumerate(ls):
            x=44*u
            for wd in l.split(' '):
                key=new in wd.lower()
                d.text((x,y+j*sz*1.12),wd,font=fe,fill=(NC if key else (235,235,240))+(int(255*a),));x+=d.textlength(wd+' ',font=fe)
    return im
def note(a,b,w=720):
    f1=F(SER,56);f2=F(SERI,48);h=190;im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w-1,h-1],28,fill=(255,214,90,250))
    for tx_,y_,f_,c_ in ((a,30,f1,INK),(b,106,f2,(70,50,10))):
        mk=tx_[-1] if tx_[-2:] in(' +',' -') else None;tx_=tx_[:-2] if mk else tx_
        d.text((36,y_),tx_,font=f_,fill=c_)
        if mk: mark(d,36+d.textlength(tx_,font=f_)+22,y_+8,44,mk=='+',(20,130,60) if mk=='+' else (200,30,40))
    return im.rotate(-2,expand=True,resample=Image.BICUBIC)
NOTEIM={k:note(v[1],v[2]) for k,v in NOTES.items()}
def screen_quiz(t,side,w,h):
    im,d=glass(w,h,int(h*0.05));u=h/400
    if t<QT[0][0]:
        if side=='L': d.text((w/2,h*0.42),'VOCABULARY',font=F(INB,int(50*u)),fill=WHITE,anchor='mm');d.text((w/2,h*0.6),'CHALLENGE',font=F(INB,int(50*u)),fill=RED,anchor='mm')
        else: d.text((w/2,h*0.4),'Say your answer',font=F(SER,int(44*u)),fill=WHITE,anchor='mm');d.text((w/2,h*0.56),'OUT LOUD',font=F(INB,int(46*u)),fill=GOLD,anchor='mm')
        return im
    k=max(i for i in range(10) if t>=QT[i][0]-0.1)
    tq,ta=QT[k];end=QT[k+1][0]-0.1 if k<9 else ta+4
    if t>=end and k==9:
        tc=T('one final',ta,4)
        if t<tc: return None
        if side=='L':
            d.text((40*u,40*u),'FINAL CHALLENGE',font=F(INB,int(30*u)),fill=GOLD)
            for j,(a_,b_) in enumerate([('1','something from yesterday'),('2','how you feel today'),('3','your work or life')]):
                tt=[T('first word',tc,4),T('second word',tc,4),T('third word',tc,4)][j]
                if t>=tt-0.1:
                    y=110*u+j*82*u;d.ellipse([40*u,y,92*u,y+52*u],fill=RED);d.text((66*u,y+26*u),a_,font=F(INB,int(30*u)),fill=WHITE,anchor='mm')
                    fz=F(SER,int(44*u))
                    while d.textlength(b_,font=fz)>w-130*u: fz=F(SER,fz.size-2)
                    d.text((108*u,y+26*u),b_,font=fz,fill=WHITE,anchor='lm')
        else:
            tw_=T('write your three',tc,4);tu=T('phillipsenglish',tc,4) if True else 0
            if t>=tu-0.2:
                d.text((w/2,h*0.4),'phillipsenglish.com',font=F(INB,int(40*u)),fill=GOLD,anchor='mm');d.text((w/2,h*0.58),'Lessons & courses',font=F(SER,int(36*u)),fill=WHITE,anchor='mm')
            elif t>=tw_-0.1:
                d.text((w/2,h*0.36),'Write your 3 sentences',font=F(SER,int(40*u)),fill=WHITE,anchor='mm');d.text((w/2,h*0.56),'IN THE COMMENTS',font=F(INB,int(40*u)),fill=GOLD,anchor='mm')
            else:
                ex=['Yesterday I watched a fascinating documentary.','Today I\'m absolutely exhausted.','Tomorrow I have a crucial meeting.']
                te=T('for example',tc,4);n=sum(1 for x in [te,T('today i',te,4),T('tomorrow',te,4)] if t>=x-0.1)
                if n==0:
                    d.text((36*u,30*u),'PICK 3 WORDS',font=F(INB,int(32*u)),fill=GOLD)
                    for q_,up_ in enumerate(UP): d.text((36*u+(q_//5)*(w/2-20*u),92*u+(q_%5)*56*u),up_[1],font=F(SER,int(44*u)),fill=WHITE)
                fe=F(SER,int(40*u));y=30*u
                for s in ex[:n]:
                    for l in wrap(s,fe,w-80*u): d.text((36*u,y),l,font=fe,fill=WHITE);y+=44*u
                    y+=14*u
        return im
    # halfway
    if k==4 and t>=ta+2.0:
        if side=='L': d.text((w/2,h*0.45),'5 / 5 ?',font=F(INB,int(80*u)),fill=WHITE,anchor='mm')
        else: d.text((w/2,h*0.38),'EXCELLENT',font=F(INB,int(56*u)),fill=GOLD,anchor='mm');d.text((w/2,h*0.58),'not "very good"',font=F(SERI,int(38*u)),fill=GREY,anchor='mm')
        return im
    if side=='L':
        d.text((36*u,30*u),f'QUESTION {k+1:02d} / 10',font=F(INB,int(32*u)),fill=GOLD)
        a_,b_=Q[k];fq=F(SER,int(58*u));words=(a_+' '+b_).split(' ');na=len(a_.split(' '))
        lines=wrap(a_+' '+b_,fq,w-60*u);y=88*u;idx=0
        for l in lines:
            x=40*u
            for wd in l.split(' '):
                d.text((x,y),wd,font=fq,fill=(RED if idx>=na and idx<na+2 else WHITE));x+=d.textlength(wd+' ',font=fq);idx+=1
            y+=66*u
    else:
        hi=[i for i,h_ in enumerate(HOLDS) if h_<=t<h_+HN[i]]
        if hi:
            h0=HOLDS[hi[0]];rem=HN[hi[0]]-(t-h0);num=int(math.ceil(rem));fr=rem-int(rem)
            cx,cy=w/2,h/2;r=120*u
            d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(60,60,66),width=int(14*u))
            d.arc([cx-r,cy-r,cx+r,cy+r],-90,-90+360*fr,fill=GOLD,width=int(14*u))
            d.text((cx,cy),str(max(1,num)),font=F(INB,int(110*u)),fill=WHITE,anchor='mm')
            d.text((cx,cy+r+34*u),'THINK…',font=F(INB,int(24*u)),fill=GREY,anchor='mm')
        elif t>=ta-0.05:
            new=UP[k][1];s=0.7+0.3*eback((t-ta)/0.35);sz=int(96*u)
            while D0.textlength(new.upper(),font=F(INB,sz))>w*0.9: sz-=3
            fn=F(INB,max(8,int(sz*s)));d.text((w/2,h*0.46),new.upper(),font=fn,fill=GOLD,anchor='mm')
            mark(d,w/2-30*u,h*0.64,60*u,True)
        else:
            d.text((w/2,h/2),'?',font=F(INB,int(160*u)),fill=(70,70,78),anchor='mm')
    return im
# scene 1 overlays
def panel(lines,title=None,w=860):
    fh=F(INB,40);fl=F(SER,74);h=60+(70 if title else 0)+len(lines)*96+30
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([0,0,w-1,h-1],32,fill=(10,10,14,232));d.rounded_rectangle([0,0,10,h-1],5,fill=RED)
    return im,d,h
def scene1(ov,t):
    tv=[T('very tired',0,1),T('very hungry',0,1),T('very happy',0,1)];tu=[T('exhausted',0,1),T('starving',0,1),T('delighted',0,1)]
    tsame=T('same situations',0,1);t10=T('today ill',0,1) if False else T('ten',0,1) if any(x=='ten' for x in txt) else T('10',0,1)
    thol=T('holiday',0,1);tnot=T('nothing grammatically',0,1);end=ST['2']
    X0=1560;Y0=330
    if tv[0]-0.1<=t<t10-0.2:
        im=Image.new('RGBA',(960,600),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([0,0,959,599],34,fill=(10,10,14,228))
        d.text((44,34),'SAME SITUATION…' if t<tsame else 'SAME SITUATIONS, STRONGER ENGLISH',font=F(INB,36),fill=GOLD)
        fo=F(SER,76);fn=F(INB,64)
        for j,(o,n) in enumerate([('very tired','EXHAUSTED'),('very hungry','STARVING'),('very happy','DELIGHTED')]):
            y=110+j*156
            if t>=tv[j]-0.1:
                d.text((44,y),"I'm "+o,font=fo,fill=WHITE if t<tu[j] else GREY)
            if t>=tu[j]-0.1:
                ow=d.textlength("I'm "+o,font=fo);d.line([44+d.textlength("I'm ",font=fo),y+40,44+ow,y+40],fill=RED,width=7)
                d.text((44+d.textlength("I'm ",font=fo),y+80),'→ '+n,font=F(INB,54),fill=GOLD)
        ov.alpha_composite(im,(X0,Y0))
    elif t10-0.2<=t<thol-0.3:
        a=clamp((t-t10+0.2)/0.3);im=Image.new('RGBA',(860,330),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([0,0,859,329],34,fill=(10,10,14,228))
        d.text((430,110),'10',font=F(INB,140),fill=GOLD,anchor='mm');d.text((430,240),'VOCABULARY UPGRADES',font=F(INB,52),fill=WHITE,anchor='mm')
        im.putalpha(im.split()[3].point(lambda v:int(v*a)));ov.alpha_composite(im,(X0,Y0+60))
    elif thol-0.3<=t<tnot-0.2:
        s=1.2-0.2*eback((t-thol+0.3)/0.35);im=Image.new('RGBA',(860,300),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([0,0,859,299],150,fill=(255,214,90,250))
        d.text((430,110),'"VERY"',font=F(INB,96),fill=INK,anchor='mm');d.text((430,215),'is going on holiday!',font=F(SERI,56),fill=(70,50,10),anchor='mm')
        im=im.rotate(4,expand=True,resample=Image.BICUBIC);im=im.resize((int(im.width*s),int(im.height*s)));ov.alpha_composite(im,(int(X0+430-im.width/2),int(Y0+200-im.height/2)))
    elif tnot-0.2<=t<end-0.2:
        im=Image.new('RGBA',(860,330),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([0,0,859,329],34,fill=(10,10,14,228))
        d.text((44,40),'"VERY" ISN\'T WRONG…',font=F(INB,40),fill=GOLD);d.text((44,120),'…the problem is using',font=F(SER,60),fill=WHITE);d.text((44,200),'it for everything.',font=F(SER,60),fill=WHITE)
        ov.alpha_composite(im,(X0,Y0+60))
# captions
def _old_chunks():
    out=[];cur=[]
    for i,w in enumerate(WD):
        cur.append(i);t=' '.join(WD[j]['w'] for j in cur);nx=WD[i+1] if i+1<len(WD) else None
        if nx is None or (w['w'][-1] in '.,?!' and len(cur)>=2) or len(t)>=32 or (nx['s']-w['e']>0.45) or len(cur)>=6 or nx['src']!=w['src']: out.append(cur);cur=[]
    return out
CW=json.load(open(R+'capwords.json'));_c=[]
for w in CW:
    x=w['w'].replace('philipsenglish','phillipsenglish').replace('recognize','recognise')
    if x.lower().startswith('vary'): x='very'+x[4:]
    if x.startswith('.') and _c: _c[-1]['w']+=x;_c[-1]['e']=w['e'];continue
    w=dict(w);w['w']=x;w['src']=int(FSRC[min(NF-1,int(w['s']*FPS))]);_c.append(w)
WDC=_c
def chunks():
    out=[];cur=[]
    for i,w in enumerate(WDC):
        cur.append(i);t=' '.join(WDC[j]['w'] for j in cur);nx=WDC[i+1] if i+1<len(WDC) else None
        if nx is None or (w['w'][-1] in '.?!') or (w['w'][-1]==',' and len(t)>=14) or len(t)>=30 or (nx['s']-w['e']>0.45) or len(cur)>=6 or nx['src']!=w['src']: out.append(cur);cur=[]
    return out
CH=chunks();FC=F(INB,72)
UPW=set(u[1] for u in UP)
def caps(ov,t):
    for h_,n_ in zip(HOLDS,HN):
        if h_<=t<h_+n_: return
    cur=None
    for i,c in enumerate(CH):
        t0=WDC[c[0]]['s']-0.06;t1=min(WDC[c[-1]]['e']+0.5,WDC[CH[i+1][0]]['s']-0.06) if i+1<len(CH) else WDC[c[-1]]['e']+0.8
        if t0<=t<t1: cur=c;break
    if not cur: return
    d=ImageDraw.Draw(ov);ws=[WDC[j]['w'] for j in cur];sp=d.textlength(' ',font=FC);wl=[d.textlength(s,font=FC) for s in ws];tot=sum(wl)+sp*(len(ws)-1)
    x=(W-tot)/2;y=1268;started=[j for j in cur if WDC[j]['s']-0.03<=t];last=started[-1] if started else None
    d.rounded_rectangle([x-24,y-14,x+tot+24,y+94],24,fill=(0,0,0,120))
    for j,s,l in zip(cur,ws,wl):
        k=re.sub(r"[^a-z]","",s.lower());act=j==last and t<WDC[j]['e']+0.3
        fill=GOLD if k in UPW else (RED if k=='very' else ((255,255,255) if act else (222,222,228)))
        d.text((x,y-(8 if act else 0)),s,font=FC,fill=fill,stroke_width=7,stroke_fill=(0,0,0));x+=l+sp
def put_screen(ov,img,r):
    x1,y1,x2,y2=r;ins=0.022*(x2-x1);w=int(x2-x1-2*ins);h=int(y2-y1-2*ins)
    if img.size!=(w,h): img=img.resize((w,h),Image.BILINEAR)
    ov.alpha_composite(img,(int(x1+ins),int(y1+ins)))
BASESZ={'main':None}
def overlay(t,fi):
    ov=Image.new('RGBA',(W,H),(0,0,0,0));src=FSRC[min(fi,NF-1)];z=FZ[min(fi,NF-1)]
    if src==1: scene1(ov,t)
    elif src in(2,3):
        r=rect(SCR['main'],1.0);w=int((r[2]-r[0])*0.956);h=int((r[3]-r[1])*0.956)
        img=screen_main(t,w,h)
        if img: put_screen(ov,img,rect(SCR['main'],z))
        for k,(tt,a,b) in NOTES.items():
            if tt-0.1<=t<min(tt+3.4,EV[k][3]):
                im=NOTEIM[k];s=1.15-0.15*eback((t-tt+0.1)/0.3);im2=im.resize((int(im.width*s),int(im.height*s)))
                ov.alpha_composite(im2,(int(2060-im2.width/2),int(950)))
    elif src==4 and TSW and t>=TSW:
        u_=t-TSW
        tu=T('phillipsenglish',TSW-3,4);tv=T('please',TSW,4)
        im=Image.new('RGBA',(960,420),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([0,0,959,419],34,fill=(10,10,14,228))
        if t<tv-0.2:
            d.text((480,120),'Lessons & courses',font=F(SER,64),fill=WHITE,anchor='mm');d.text((480,250),'phillipsenglish.com',font=F(INB,76),fill=GOLD,anchor='mm')
        else:
            d.text((480,110),'Please don\'t say',font=F(SER,64),fill=WHITE,anchor='mm');d.text((480,215),'"very good"',font=F(INB,80),fill=RED,anchor='mm');d.text((480,320),'say EXCELLENT',font=F(INB,62),fill=GOLD,anchor='mm')
        ov.alpha_composite(im,(1590,560))
        if u_<0.35:
            fl=Image.new('RGBA',(W,H),(255,255,255,int(255*(1-u_/0.35))));ov.alpha_composite(fl)
    elif src==4:
        if TSW and TSW-0.12<=t<TSW:
            ov.alpha_composite(Image.new('RGBA',(W,H),(255,255,255,int(255*(t-TSW+0.12)/0.12))))
        for side in 'LR':
            r=rect(SCR[side],1.0);w=int((r[2]-r[0])*0.956);h=int((r[3]-r[1])*0.956)
            img=screen_quiz(t,side,w,h)
            if img: put_screen(ov,img,rect(SCR[side],z))
    caps(ov,t);return ov
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]!='run':
        for tt in sys.argv[1:]:
            t=float(tt);fr=round(t*FPS)
            r=subprocess.run(['ffmpeg','-v','error','-ss',f'{fr/FPS:.4f}','-i',R+'base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
            b=Image.frombytes('RGB',(W,H),r).convert('RGBA');b.alpha_composite(overlay(t,fr));b.convert('RGB').resize((960,540)).save(R+f'../w/g_{tt}.jpg')
        sys.exit()
    a0=int(sys.argv[2]) if len(sys.argv)>2 else 0;a1=int(sys.argv[3]) if len(sys.argv)>3 else NF
    dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a0/FPS:.4f}','-i',R+'base.mp4','-frames:v',str(a1-a0),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p',R+f'gfx_{a0}.mp4'],stdin=subprocess.PIPE)
    for i in range(a0,a1):
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3:break
        b=Image.frombytes('RGB',(W,H),raw).convert('RGBA');b.alpha_composite(overlay(i/FPS,i));enc.stdin.write(b.convert('RGB').tobytes())
        if i%600==0:print(i,flush=True)
    enc.stdin.close();enc.wait()
