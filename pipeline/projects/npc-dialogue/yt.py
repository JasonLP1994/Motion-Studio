"""YouTube lesson renderer. usage: yt.py still OUT t[:part] ... | yt.py render PART f0 f1 out.mp4"""
import sys,subprocess,os
from data import *
from map_art import PIN,MID
S=1.5;VW,VH=3840,2160;U=lambda v:int(round(v*S))
PX,PW=1500,1000   # panel left / width in 2560 units
EL=[]   # elements
def add(part,t0,t1,x,y,sp,an='slide',z=0,**k):EL.append(dict(p=part,t0=t0,t1=t1,x=x*S,y=y*S,sp=sp,an=an,z=z,**k))
GAP=14
BROLL=[]
HOLDS={it['line']:it for it in D['main']['items'] if it['k']=='hold'}
L=lambda n:D['main']['lines'][str(n)]
def linebar(tag,text,hot,acc,kind,w=PW,z=66):return line_bar(S,w,tag,text,hot,acc,kind,z)
def secof(n):return LNF[n]
LNF={it['line']:it['f'] for p in('hook','main') for it in D[p]['items'] if it['k']=='seg'}
TOP=130
# ---------- hook
H=lambda n,p=None,**k:cue(WH,n,p,**k)
a4=ACC['4']
t=H(4,'your English');y=TOP
s,z_,_=linebar('','Your grammar: perfect','perfect',(110,240,150),'note',PW,70);add('hook',H(4,'even when'),H(5)-.05,PX,y,s);y+=z_[1]/S+GAP
b,z_=big_bar(S,PW,'SOUNDS ROBOTIC',a4);add('hook',H(4,'sound a'),H(5)-.05,PX,y,b,'pop')
y=TOP;h_,z_=head_bar(S,PW,'NPC DIALOGUE',0,0,a4);add('hook',H(5,"you'll"),19.9,PX,y,h_);y+=z_[1]/S+GAP
for i,(tx,ph) in enumerate((('I understand.','npcs'),('I’m ready.','repeat'),('I’m very busy.','predictable'))):
    s,z_,_=linebar('NPC',tx,None,a4,'npc',PW,70);add('hook',H(5,ph),19.9,PX,y,s);y+=z_[1]/S+GAP
b,z_=big_bar(S,PW,'SAME OLD LINES',a4);add('hook',H(5,'lines'),19.9,PX,y,b,'pop');y+=z_[1]/S+GAP
s,z_,_=linebar('','Textbooks do it too','Textbooks',a4,'note',PW,70);add('hook',H(6,'textbooks'),19.9,PX,y,s)
M=lambda n,p=None,**k:cue(WM,n,p,**k)
# ---------- intro of the lesson
b,z_=big_bar(S,PW,'JASON PHILLIPS',a4,120);add('main',.35,M(8)-.1,PX,TOP+190,b);s,z2,_=linebar('','British English teacher',None,a4,'note',PW,64);add('main',.55,M(8)-.1,PX,TOP+190+z_[1]/S+GAP,s)
h_,z_=head_bar(S,PW,'FINAL MISSION',0,0,a4);add('main',M(8),M(9)-.1,PX,TOP+190,h_);b,z2=big_bar(S,PW,'4 REAL SITUATIONS',a4,130);add('main',M(8,'test'),M(9)-.1,PX,TOP+190+z_[1]/S+GAP,b,'pop')
def loc(f,t0,t1):
    a,b_=LOC[f];b,z_=big_bar(S,PW,a,ACC[f],165);add('main',t0,t1,PX,TOP+210,b,'pop');s,_,_=linebar('',b_,None,ACC[f],'note',PW,72);add('main',t0+.18,t1,PX,TOP+210+z_[1]/S+GAP,s)
loc('4',M(9)-.05,M(10)-.1);loc('3',L(34)+.15,M(34,'but')-.1);loc('2',L(58)+.12,M(58,"i'm")-.1);loc('1',L(82)+.15,M(83)-.05)
# garage intro: grammar ok, personality
s,z_,_=linebar('','Good grammar','Good',(110,240,150),'note',PW,72);add('main',M(34,'but'),M(36)-.1,PX,TOP+210,s)
b,z2=big_bar(S,PW,'ADD PERSONALITY',ACC['3'],140);add('main',M(34,'personality'),M(36)-.1,PX,TOP+210+z_[1]/S+GAP,b,'pop')
# ---------- expressions
EXT={};nxt={1:15,2:20,3:25,4:None,5:40,6:44,7:49,8:None,9:63,10:68,11:74,12:None}
END={4:L(34),8:L(58),12:L(82)}
for e in EX:
    n,l0,l1,big,hot,rows=e;acc=ACC[LNF[l0]];t1=END.get(n) or L(nxt[n])-.02;EXT[n]=(cue(WM,l0),t1);y=TOP
    ts=[M(r[1],r[2]) if r[0]=='BIG' else M(r[3],r[4],k=(r[5] if len(r)>5 else 0)) for r in rows]
    fixd=[i for i,r in enumerate(rows) if r[0]=='BIG' or r[1]=='NPC'];rest=sorted([i for i in range(len(rows)) if i not in fixd],key=lambda i:ts[i]);od=fixd+rest;rows=[rows[i] for i in od];ts=[ts[i] for i in od]
    h_,z_=head_bar(S,PW,f'DIALOGUE {n}/12',n,12,acc);add('main',min(ts)-.25,t1,PX,y,h_);y+=z_[1]/S+GAP
    for r,t in zip(rows,ts):
        if r[0]=='BIG':
            b,z_=big_bar(S,PW,' '.join(big) if len(big)==1 else big[0],acc,150,big if len(big)>1 else None);add('main',t-.04,t1,PX,y,b,'pop',key=n);y+=z_[1]/S+GAP
        else:
            s,z_,g=linebar(r[1],r[2],hot if r[0]=='you' else ('“I agree”' if 'I agree' in r[2] else None),acc,r[0]);strike=None
            if r[1]=='NPC':strike=max(t+.7,M(rows[[q[0] for q in rows].index('BIG')][1],rows[[q[0] for q in rows].index('BIG')][2])+.35) if n in(1,) else max(t+.55,ts[1]+.3)
            add('main',t-.04,t1,PX,y,s,'slide',strike=strike,geo=g);y+=z_[1]/S+GAP
    if n==9:   # joke: three more things appear
        for i,tx in enumerate(('+1 new task','+1 new task','+1 new task')):
            s,z_,_=linebar('',tx,'+1',RED,'note',326,56);add('main',M(62,'three')+i*.32,t1,PX+i*337,y+0,s,'pop')
# ---------- quiz
QH=[]
for i,(a,b_,opt,ans,sit,opts,key) in enumerate(QZ):
    acc=ACC['1'];t0=L(a)-.02 if a!=84 else M(84);t1=L((88,91,94,97)[i])-.02;y=TOP;hd=HOLDS[ans]['o']/30;ta=M(ans,"I'm good") if i==0 else M(ans,"i'll") if i==1 else M(ans)
    h_,z_=head_bar(S,PW,f'SITUATION {i+1}/4',i+1,4,acc);add('main',t0,t1,PX,y,h_);y+=z_[1]/S+GAP
    s,z_,_=linebar('',sit,None,acc,'note',PW,66);add('main',M(b_,None) if i in(0,) else M(a,('','someone','your','you')[i] if i!=1 else 'someone'),t1,PX,y,s);y+=z_[1]/S+GAP+10
    if opts:
        for j,o in enumerate(opts):
            tx=(o[0].upper()+o[1:]).replace("'",'’');s,z_,g=linebar('ABC'[j],tx,None,acc,'them',PW,76);t=M(opt,o)
            add('main',t-.04,ta if j==key else t1,PX,y,s,'slide',dim=None if j==key else ta)
            if j==key:
                g_=big_bar(S,PW,tx.upper().replace("'",'’'),acc,z_[1]/S*.86)[0];g2,zz=big_bar(S,PW,tx.upper().replace("'",'’'),acc,86);add('main',ta,t1,PX,y+(z_[1]-zz[1])/2/S,g2,'pop')
            y+=z_[1]/S+GAP
    else:
        s,z_,_=linebar('YOU','. . . . . . . .',None,acc,'you',PW,76);add('main',M(opt),ta,PX,y,s);b,zz=big_bar(S,PW,key.upper().replace("'",'’'),acc,130);add('main',ta,t1,PX,y,b,'pop');y+=max(z_[1],zz[1])/S+GAP
    QH.append((hd,hd+3,y+118))
t97=M(97);h_,z_=head_bar(S,PW,'MISSION COMPLETE',4,4,ACC['1']);add('main',t97,M(99)-.05,PX,TOP+150,h_);b,z2=big_bar(S,PW,'YOUR SCORE: ?/4',ACC['1'],140);add('main',t97+.1,M(99)-.05,PX,TOP+150+z_[1]/S+GAP,b,'pop')
y=TOP+60;t1=M(100,"it's")-.05;h_,z_=head_bar(S,PW,'STILL CORRECT',0,0,ACC['1']);add('main',M(99,'nothing'),t1,PX,y,h_);y+=z_[1]/S+GAP
for tx,ph in (('I understand.','I understand'),('I’m ready.',"I'm ready"),('I’m very busy.',"I'm very")):
    s,z_,_=linebar('OK',tx,None,ACC['1'],'you',PW,76);add('main',M(99,ph),t1,PX,y,s);y+=z_[1]/S+GAP
# recap list of 12, two columns
y=TOP;t0=M(100,"it's");t1=M(103)-.05;h_,z_=head_bar(S,PW,'12 NEW OPTIONS',12,12,ACC['1']);add('main',t0,t1,PX,y,h_);y+=z_[1]/S+GAP;tt=M(100,'communicate',end=True)-t0-.6
for i,e in enumerate(EX):
    f=LNF[e[1]];tx=e[4][0].upper()+e[4][1:];s,z_,_=linebar('',tx,tx,ACC[f],'note',PW,60);
    add('main',t0+.3+tt*i/12,t1,PX,y+i*0,s) if False else None
for i,e in enumerate(EX):
    f=LNF[e[1]];tx=e[4][0].upper()+e[4][1:];b,z_=big_bar(S,494,tx.upper(),ACC[f],58) if len(tx)<17 else big_bar(S,494,' '.join(e[3]),ACC[f],46,tuple(e[3]) if len(e[3])>1 else None);add('main',t0+.3+tt*i/12,t1,PX+(i//6)*506,y+(i%6)*138+(128-z_[1]/S)/2,b,'pop')
s,z_,_=linebar('NEXT','Use them in your next English conversation','next English conversation',ACC['1'],'you',PW,72);add('main',M(103),M(104)-.05,PX,TOP+250,s)
h_,z_=head_bar(S,PW,'UNLOCKED',12,12,ACC['1']);add('main',M(104,'unlocked'),M(105)-.05,PX,TOP+200,h_);b,z2=big_bar(S,PW,'',ACC['1'],140,('12 NEW DIALOGUE','OPTIONS'));add('main',M(104,'12'),M(105)-.05,PX,TOP+200+z_[1]/S+GAP,b,'pop')
s,_,_=linebar('','Used so far: 0','0',RED,'note',PW,72);add('main',M(104,'not to'),M(105)-.05,PX,TOP+200+(z_[1]+z2[1])/S+2*GAP,s)
b,z_=big_bar(S,PW,'YOUR FAVOURITE?',ACC['1'],140);add('main',M(105,'let'),M(106)-.05,PX,TOP+200,b,'pop');s,_,_=linebar('','Tell me in the comments','comments',ACC['1'],'note',PW,72);add('main',M(105,'comments')-.1,M(106)-.05,PX,TOP+200+z_[1]/S+GAP,s)
TE=D['main']['n']/30+1
b,z_=big_bar(S,PW,'SUBSCRIBE',ACC['1'],150);add('main',M(106,'subscribe'),TE,PX,TOP+200,b,'pop');s,_,_=linebar('','phillipsenglish.com',None,ACC['1'],'note',PW,80);add('main',M(106,'visit'),TE,PX,TOP+200+z_[1]/S+GAP,s)
# ---------- B-roll (line, phrase, end phrase, clip, in)
def br(part,a,b,clip,cin,chip=None,acc=None):BROLL.append(dict(p=part,f0=round(a*30),f1=round(b*30),clip=clip,cin=cin,chip=chip,acc=acc))
br('hook',H(4,'a little')-.1,H(4,'a little')+1.75,20961,2)
br('main',M(37,'to go'),M(37,"you'd")-.05,4672,3,'IT’S YOUR CALL',ACC['3'])
br('main',M(51,'postpone')-.1,M(51,'finished')-.0,23116,2,'FAIR ENOUGH',ACC['3'])
br('main',M(62)-.05,M(62,'three')-.08,24055,1,'I’M SNOWED UNDER',ACC['2'])
br('main',M(69,'accept')-.05,M(69,'agreement',end=True)+.12,46755,1,'YOU’VE GOT YOURSELF A DEAL',ACC['2'])
br('main',M(79,'if you'),M(79,'if you')+2.7,9704,3,'LET’S PLAY IT BY EAR',ACC['2'])
CHIP={b['chip']:big_bar(S,min(1000,tl(b['chip'],BI,76)+110),b['chip'],b['acc'],76)[0] for b in BROLL if b['chip']}
# ---------- captions
CAPS={}
for p,W in(('hook',WH),('main',WM)):
    C=chunks(W,38);o=[]
    for i,c in enumerate(C):
        a=c[0]['s']-.05;b=c[-1]['e']+.35
        if i+1<len(C):b=min(b,C[i+1][0]['s']-.05)
        for h in D[p]['items']:
            if h['k'] in('hold','travel') and a<h['o']/30<b:b=h['o']/30
        o.append((a,b,c))
    CAPS[p]=o
# ---------- camera: a new framing every few seconds
HX={'4':.448,'3':.40,'2':.415,'1':.45}
Z={'W':(1.0,1.035),'M':(1.12,1.15),'C':(1.25,1.28),'I':(1.0,1.11),'O':(1.16,1.05),'MC':(1.18,1.21)}
PAT=['W','M','I','C','W','MC','O','M','W','C','I','MC']
SHOT={}
def shots(p):
    its=[i for i in D[p]['items']];out=[];pi=0;W=WH if p=='hook' else WM
    for it in its:
        if it['k']=='travel':continue
        if it['k']=='hold':out.append([it['o'],it['n'],'H',None]);continue
        cuts=[0];ws=[w for w in W if it['o']/30<=w['s']<(it['o']+it['n'])/30]
        for a,b in zip(ws,ws[1:]):
            c=round(((a['e']+b['s'])/2)*30)-it['o']
            if c-cuts[-1]>=135 and it['n']-c>=45 and (b['s']-a['e']>.05 or a['w'][-1] in ',.' or c-cuts[-1]>180):cuts.append(c)
        cuts.append(it['n'])
        for a,b in zip(cuts,cuts[1:]):
            new=not out or out[-1][2]=='H' or out[-1][3]!=it['f'] or out[-1][1]>=66
            if new:
                k='W' if (not out or out[-1][3] not in(it['f'],None)) else PAT[pi%len(PAT)];pi+=1
                if out and out[-1][2]==k:k=PAT[pi%len(PAT)];pi+=1
                out.append([it['o']+a,b-a,k,it['f']])
            else:out[-1][1]+=b-a
    for i,o in enumerate(out):   # holds keep the previous framing
        if o[2]=='H':o[2]='H'+out[i-1][2];o[3]=out[i-1][3]
    return out
SHOT={p:shots(p) for p in('hook','main')}
def cam(p,f):
    for o,n,k,s in SHOT[p]:
        if o<=f<o+n:
            u=(f-o)/max(1,n)
            if k[0]=='H':z=Z[k[1:]][1]*(1+.03*u)
            else:a,b=Z[k];e=u if k not in'IO' else u*u*(3-2*u);z=a+(b-a)*e
            break
    else:z=1.0;s=None
    hx=HX.get(s,.43);x=cl(hx-.37/z,0,1-1/z);y=cl(.47-.465/z,0,1-1/z);return z,x,y
def frame_cam(fr,p,f):
    z,x,y=cam(p,f)
    if z<=1.0005:return fr.copy()
    return cv2.warpAffine(fr,np.float32([[z,0,-x*VW*z],[0,z,-y*VH*z]]),(VW,VH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def ring(fr,p,f):
    if p!='main':return
    t=f/30
    for a,b,y in QH:
        if a<=t<b:
            u=t-a;k=int(u);r=96;sz=int((r*2+40)*S);im=Image.new('RGBA',(sz*2,sz*2),(0,0,0,0));d=ImageDraw.Draw(im);c=sz;q=r*S*2;d.ellipse([c-q,c-q,c+q,c+q],fill=INK+(235,));w=int(16*S*2);d.arc([c-q+w,c-q+w,c+q-w,c+q-w],-90,-90+360*(1-(u-k)),fill=ACC['1']+(255,),width=w);im=im.resize((sz,sz),Image.LANCZOS);d=ImageDraw.Draw(im);txt(d,sz/2,sz/2,str(3-k),BI,130*S,WHITE,'mm');put(fr,arr(im),(PX+PW/2)*S-sz/2,min(y,1120)*S-sz/2,cl(u/.12))
def overlay(fr,p,f,cap_only=False,capoff=False):
    t=f/30
    if not cap_only:
        for e in ELP[p]:
            if not e['t0']<=t<e['t1']:continue
            u=t-e['t0'];o=min(cl(u/.13),cl((e['t1']-t)/.12) if e.get('fade',1) else 1);x,y=e['x'],e['y'];sp=e['sp']
            if e['an']=='slide':x+=(1-eo(u/.28))*70*S
            elif u<.26:
                k=.86+.14*eb(u/.26);rgb,ia=sp;h,w=ia.shape[:2];w2,h2=int(w*k),int(h*k);sp=(cv2.resize(rgb,(w2,h2)),cv2.resize(ia,(w2,h2))[...,None]);x+=(w-w2)*.12;y+=(h-h2)/2
            if e.get('dim') and t>=e['dim']:o*=1-.62*cl((t-e['dim'])/.25)
            put(fr,sp,x,y,o)
            if e.get('strike') and t>=e['strike']:
                gx,Ls,lh,z=e['geo'];q=eo((t-e['strike'])/.3)
                for i,ln in enumerate(Ls):
                    yy=int(e['y']+19*S+lh*i+z*.52);cv2.line(fr,(int(e['x']+gx-6*S),yy),(int(e['x']+gx-6*S+(ln+12*S)*q),yy),RED,int(6*S),cv2.LINE_AA)
        ring(fr,p,f)
    if capoff:return
    for a,b,c in CAPS[p]:
        if a<=t<b:
            i=max([j for j,w in enumerate(c) if w['s']-.04<=t] or [0]);f_=[it for it in D[p]['items'] if it['k']=='seg' and it['o']<=f];acc=ACC[f_[-1]['f']] if f_ else ACC['4']
            sp,(w,h)=cap(S,tuple(q['w'] for q in c),i,92,acc,1900);put(fr,sp,(VW-w)/2,1325*S-h*.62);break
ELP={p:[e for e in EL if e['p']==p] for p in('hook','main')}
# ---------- frames
class Src:
    def __init__(s,f,a):s.p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',f'{a/30-.002 if a else 0:.4f}','-i',R+f'src/s{f}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=VW*VH*3)
    def read(s):
        b=s.p.stdout.read(VW*VH*3);return np.frombuffer(b,np.uint8).reshape(VH,VW,3) if len(b)==VW*VH*3 else None
    def close(s):s.p.stdout.close();s.p.kill();s.p.wait()
GR=np.clip(((np.arange(256)/255.-.5)*1.05+.5)*255+1,0,255).astype(np.uint8)
def one(f,a):q=Src(f,a);r=q.read();q.close();return r
def blur(fr,k):
    s=cv2.resize(fr,(VW//4,VH//4),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(s,(0,0),k),(VW,VH))
def zoomf(fr,z):return cv2.warpAffine(fr,np.float32([[z,0,VW/2*(1-z)],[0,z,VH/2*(1-z)]]),(VW,VH),flags=cv2.INTER_LINEAR)
MAP=None
def bez(P,u):
    a=np.array(P,float);return ((1-u)**3*a[0]+3*u*(1-u)**2*a[1]+3*u*u*(1-u)*a[2]+u**3*a[3])
def travel(u_f,n,fa,fb,A,B):
    """u_f frame inside the transition; A last frame (as shown), B first frame of the next place"""
    global MAP
    if MAP is None:MAP=np.load(R+'map.npy')
    u=u_f/n;m=cl((u_f-10)/(n-24));e=m*m*(3-2*m);P=MID[(fa,fb)];c=bez(P,e);zz=1.75-.75*math.sin(math.pi*cl(u_f/n))
    zz*=1.05;fr=cv2.warpAffine(MAP,np.float32([[zz,0,VW/2-(c[0]+1300)*zz],[0,zz,VH/2-(c[1]+900)*zz]]),(VW,VH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    pr=lambda q:(int((q[0]-c[0])*zz+VW/2),int((q[1]-c[1])*zz+VH/2));full=[pr(bez(P,v)) for v in np.linspace(0,1,60)];done=[pr(bez(P,v)) for v in np.linspace(0,max(.001,e),60)]
    cv2.polylines(fr,[np.array(full,np.int32)],False,(120,110,150),14,cv2.LINE_AA);cv2.polylines(fr,[np.array(done,np.int32)],False,ACC[fb],26,cv2.LINE_AA)
    for k in '4321':
        x,y=pr(PIN[k])
        if -300<x<VW+300 and -300<y<VH+300:
            cv2.circle(fr,(x,y),44,INK,-1,cv2.LINE_AA);cv2.circle(fr,(x,y),34,ACC[k],-1,cv2.LINE_AA)
            sp,(w,h)=big_bar(S,tl(LOC[k][0],BI,74)+110,LOC[k][0],ACC[k],74);put(fr,sp,x-w/2,y-h-62)
    x,y=pr(c);r=int(52+10*math.sin(u_f*.5));cv2.circle(fr,(x,y),r+16,(255,255,255),6,cv2.LINE_AA);cv2.circle(fr,(x,y),26,(255,255,255),-1,cv2.LINE_AA)
    if u_f<11:v=(u_f/11)**1.6;fr=cv2.addWeighted(blur(zoomf(A,1+.9*v),1+14*v),1-v,fr,v,0)
    if u_f>n-13:v=1-((n-1-u_f)/12)**1.4;q=1-v;fr=cv2.addWeighted(fr,1-v,blur(zoomf(B,1+.7*q),.4+12*q) if q>.02 else B,v,0)
    return fr
class BR_:
    def __init__(s,b):
        n=b['f1']-b['f0'];s.n=n;s.p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(b['cin']),'-i',R+f"../broll/{b['clip']}.mp4",'-vf',f"fps=30,scale={VW}:{VH}:force_original_aspect_ratio=increase:flags=lanczos,crop={VW}:{VH},unsharp=5:5:0.5,eq=contrast=1.04:saturation=1.05",'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=VW*VH*3)
    def read(s):
        b=s.p.stdout.read(VW*VH*3);return np.frombuffer(b,np.uint8).reshape(VH,VW,3) if len(b)==VW*VH*3 else None
def place(p,f):
    """raw camera frame source for timeline frame f"""
    for i,it in enumerate(D[p]['items']):
        if it['o']<=f<it['o']+it['n']:return i,it
def tweak(fr):return cv2.LUT(fr,GR)
def finish(raw,p,f,brf=None,b=None,hold=False):
    fr=(zoomf(brf,1+.05*(f-b['f0'])/(b['f1']-b['f0'])) if b else frame_cam(raw,p,f)).copy()
    if not b:fr=tweak(fr)
    if hold:
        it=place(p,f)[1];q=1-.28*cl((f-it['o'])/8);fr=(fr*q).astype(np.uint8)
    if b:
        if b['chip']:put(fr,CHIP[b['chip']],70*S,64*S,cl((f-b['f0'])/5))
        overlay(fr,p,f,cap_only=True)
    else:overlay(fr,p,f)
    return fr
def rawat(p,i,f):
    I=D[p]['items'];it=I[i]
    if it['k']=='seg':return one(it['f'],it['a']+f-it['o'])
    q=I[i-1];return one(q['f'],q['a']+q['n']-1)
def still(p,t):
    f=round(t*30);i,it=place(p,f);b=next((b for b in BROLL if b['p']==p and b['f0']<=f<b['f1']),None)
    if it['k']=='travel':
        q=D[p]['items'][i-1];n=D[p]['items'][i+1];return travel(f-it['o'],it['n'],q['f'],n['f'],finish(rawat(p,i-1,it['o']-1),p,it['o']-1),finish(rawat(p,i+1,n['o']),p,n['o']))
    if b:
        B=BR_(b)
        for _ in range(f-b['f0']+1):x=B.read()
        B.p.kill();return finish(None,p,f,x,b)
    return finish(rawat(p,i,f),p,f,hold=it['k']=='hold')
def render(p,f0,f1,out):
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{VW}x{VH}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','15360',out],stdin=subprocess.PIPE)
    cur=None;src=None;last=None;B=None;BC=None;lastb=None;f=f0;A=None;shown=None
    while f<f1:
        i,it=place(p,f)
        if it['k']=='seg':
            if cur!=i:
                pv=D[p]['items'][i-1] if i else None
                if not(src and cur==i-1 and pv and pv['k']=='seg' and pv['f']==it['f'] and pv['a']+pv['n']==it['a']):
                    if src:src.close()
                    src=Src(it['f'],it['a']+f-it['o'])
                cur=i
            r=src.read()
            if r is not None:last=r
            b=next((b for b in BROLL if b['p']==p and b['f0']<=f<b['f1']),None);x=None
            if b:
                if BC is not b:
                    B=BR_(b);BC=b
                    for _ in range(f-b['f0']):B.read()
                x=B.read();x=lastb if x is None else x;lastb=x
            fr=finish(last,p,f,x,b)
        elif it['k']=='hold':
            if last is None or cur is None:last=rawat(p,i,f)
            fr=finish(last,p,f,hold=True)
        else:
            q=D[p]['items'][i-1];n=D[p]['items'][i+1]
            if A is None or A[0]!=i:A=(i,finish(rawat(p,i-1,it['o']-1),p,it['o']-1),finish(rawat(p,i+1,n['o']),p,n['o']))
            fr=travel(f-it['o'],it['n'],q['f'],n['f'],A[1],A[2])
        enc.stdin.write(fr.tobytes());f+=1
    enc.stdin.close();enc.wait();print('ok',out,f1-f0,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='render':render(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
    elif sys.argv[1]=='still':
        from concurrent.futures import ProcessPoolExecutor
        A=[(a.split(':')[1] if ':' in a else 'main',float(a.split(':')[0])) for a in sys.argv[3:]]
        with ProcessPoolExecutor(4) as ex:R_=list(ex.map(still,[a[0] for a in A],[a[1] for a in A]))
        if len(R_)==1:Image.fromarray(R_[0]).save(sys.argv[2],quality=92)
        else:
            c=3;w,h=1000,562;o=Image.new('RGB',(c*w,-(-len(R_)//c)*h))
            for i,r in enumerate(R_):o.paste(Image.fromarray(r).resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
            o.save(sys.argv[2],quality=90)
