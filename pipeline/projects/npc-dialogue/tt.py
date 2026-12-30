"""Full-screen TikToks from the same cut. usage: tt.py still OUT k:t ... | tt.py render k [k..]   (t = seconds inside the TikTok)"""
import sys,subprocess
import yt
from yt import *

S1=1.0;TW,TH=1080,1920;Y0=260;CH=1660;SC=CH/VH;CWs=TW/SC
TTS={ # name, part ranges [(part,first line,last line)], hook, cta
1:('NPC_English',[('hook',4,6),('main',10,14)],['Your English','sounds like an NPC']),
2:('No_Idea',[('main',15,19)],['Stop saying','“I don’t know”']),
3:('Good_To_Go',[('main',20,28)],['Better than','“I’m ready”']),
4:('Your_Call',[('main',36,39)],['Can’t decide?','Say this']),
5:('I_Messed_Up',[('main',40,43)],['Made a mistake?','Say this']),
6:('Not_My_Thing',[('main',44,48)],['Don’t like it?','Say this politely']),
7:('Fair_Enough',[('main',49,54)],['The most British','reply ever']),
8:('Snowed_Under',[('main',58,62)],['Stop saying','“I’m very busy”']),
9:('Mull_It_Over',[('main',63,66)],['Need time','to decide?']),
10:('Got_A_Deal',[('main',68,72)],['How natives','accept an offer']),
11:('Play_It_By_Ear',[('main',74,79)],['No fixed plan?','Say this']),
12:('Quiz',[('main',83,97)],['Can you score','4 out of 4?']),
13:('12_Options',[('main',99,104)],['“I understand”','isn’t wrong, but...'])}
CTA={1:('MORE NATURAL ENGLISH','Follow @phillipsenglish'),12:('COMMENT YOUR SCORE','Full lesson on YouTube'),13:('ALL 12 ON YOUTUBE','Follow @phillipsenglish')}
TAIL=45
def lastf(p,n):
    its=[i for i in D[p]['items'] if i['line']==n and i['k']=='seg'];return its[-1]['o']+its[-1]['n']
ST={2:'instead of',3:"I'm good",5:'I messed',6:"it's not",8:"I'm snowed",9:"I'll mull",10:"you've got",11:"let's play"}   # start on the phrase, not on "Next," / "Our next expression is"
def gapstart(p,t):
    """frame just before the phrase: a cut point near the word, else the end of the last quiet stretch"""
    c=[i['o'] for i in D[p]['items'] if i['k']=='seg' and -.35<=i['o']/30-t<=.12]
    if c:return max(c)
    q=int((t-.45)*100);e=[float(np.abs(VOI[(q+i)*480:(q+i+1)*480]).max()) for i in range(60)];th=max(.03,min(e)*1.3);z=[i for i in range(60) if e[i]<=th];return int((q+z[-1]+1)/100*30)
VOI=np.load('a/v.npy')
def rng(k):
    out=[]
    for j_,(p,a,b) in enumerate(TTS[k][1]):
        f0=round(D[p]['lines'][str(a)]*30);nx=next(i for i in D[p]['items'] if i['line']==a and i['k']=='seg');f0=nx['o']
        if j_==0 and k in ST:f0=max(f0,gapstart(p,M(a,ST[k])))
        out.append((p,f0,lastf(p,b)))
    return out
def lay(lst):return lst
W1=980
TE={}
def tadd(p,t0,t1,y,sp,an='pop',cx=540,**k):TE.setdefault(p,[]).append(dict(t0=t0,t1=t1,y=y,sp=sp,an=an,cx=cx,**k))
def lb(tag,text,hot,acc,kind,z=62,w=W1):return line_bar(S1,w,tag,text,hot,acc,kind,z)
def fitw(text,z,tag):return min(W1,int(tl(text,SB,z)+100+(tl(tag,BI,36)+50 if tag else 0)))
def stack(p,acc,big,rows,t0,t1,npcidx):
    """big phrase stays on top; under it one line at a time (newest wins)"""
    (tb,txtb)=big;b,z_=big_bar(S1,min(W1,tl(txtb,BI,150)+110),txtb,acc,150);hb=z_[1]
    tb0=tb-.04;npc=[r for r in rows if r[0]=='npc' and r[1]=='NPC']
    tadd(p,tb0,t1,112,b,'pop')
    rs=sorted(rows,key=lambda r:r[5])
    for i,r in enumerate(rs):
        e=rs[i+1][5]-.04 if i+1<len(rs) else t1
        if e-r[5]<.5:continue
        z=60;w=fitw(r[2],z,r[1]);s,sz,g=lb(r[1],r[2],r[6],acc,r[0],z,w)
        early=r[5]<tb0;y=112+hb+16
        tadd(p,r[5]-.04,e,y,s,'slide',strike=(r[5]+.75 if r[1]=='NPC' else None),geo=g)
for e in EX:
    n,l0,l1,big,hot,rows=e;acc=ACC[LNF[l0]];R2=[]
    for r in rows:
        if r[0]=='BIG':tb=M(r[1],r[2]);continue
        R2.append((r[0],r[1],r[2],r[3],r[4],M(r[3],r[4],k=(r[5] if len(r)>5 else 0)),hot if r[0]=='you' else ('“I agree”' if 'I agree' in r[2] else None)))
    if n==9:R2.append(('note','','+3 new tasks',62,'three',M(62,'three'),'+3'))
    stack('main',acc,(tb,' '.join(big)),R2,L(l0),EXT[n][1],0)
b,z_=big_bar(S1,760,'SOUNDS ROBOTIC',a4,124);tadd('hook',H(4,'sound a'),H(5)-.05,112,b);s,_,_=lb('','Your grammar: perfect','perfect',(110,240,150),'note',62,620);tadd('hook',H(4,'even when'),H(5)-.05,112+z_[1]+16,s,'slide')
b,z_=big_bar(S1,760,'SAME OLD LINES',a4,124);tadd('hook',H(5,'lines'),19.9,112,b)
for i,(tx,ph,ed_) in enumerate((('I understand.','npcs','repeat'),('I’m ready.','repeat','predictable'),('I’m very busy.','predictable',None))):
    s,_,g=lb('NPC',tx,None,a4,'npc',62,520);tadd('hook',H(5,ph),H(5,ed_) if ed_ else H(6)-.05,112+z_[1]+16,s,'slide')
s,_,_=lb('','Textbooks do it too','Textbooks',a4,'note',62,560);tadd('hook',H(6),19.9,112+z_[1]+16,s,'slide')
# quiz
TQ=[]
for i,(a,b_,opt,ans,sit,opts,key) in enumerate(QZ):
    acc=ACC['1'];t0=M(a);t1=L((88,91,94,97)[i])-.02;hd=HOLDS[ans]['o']/30;ta=M(ans,"I'm good") if i==0 else M(ans,"i'll") if i==1 else M(ans)
    s,z_,_=lb('',sit if i!=1 else 'You’re offered a job, but need time to decide.',None,acc,'note',52 if i!=1 else 50,W1);assert i>1 or z_[1]<100,z_;tadd('main',t0+.3,t1,96,s,'slide');y=96+z_[1]+10
    if opts:
        for j,o in enumerate(opts):
            tx=(o[0].upper()+o[1:]).replace("'",'’');s,sz,_=lb('ABC'[j],tx,None,acc,'them',54,640);t=M(opt,o);yy=y+j*(sz[1]+8)
            tadd('main',t-.04,ta if j==key else t1,yy,s,'slide',cx=370,dim=None if j==key else ta)
            if j==key:g2,zz=big_bar(S1,640,tx.upper(),acc,60);tadd('main',ta,t1,yy+(sz[1]-zz[1])/2,g2,'pop',cx=370)
        TQ.append((hd,hd+3,870,y+130))
    else:
        s,sz,_=lb('YOU','. . . . . . . .',None,acc,'you',60,640);tadd('main',M(opt),ta,y+20,s,'slide',cx=370);g2,zz=big_bar(S1,W1,key.upper().replace("'",'’'),acc,120);tadd('main',ta,t1,y+10,g2,'pop');TQ.append((hd,hd+3,870,y+90))
b,z_=big_bar(S1,860,'YOUR SCORE: ?/4',ACC['1'],140);tadd('main',M(97)-.05,M(99)-.05,130,b)
b,z_=big_bar(S1,760,'STILL CORRECT',ACC['1'],124);tadd('main',M(99,'nothing'),M(100)-.05,112,b)
for tx,ph,e_ in (('I understand.','I understand',M(99,"I'm ready")),('I’m ready.',"I'm ready",M(99,"I'm very")),('I’m very busy.',"I'm very",M(100)-.05)):
    s,_,_=lb('OK',tx,None,ACC['1'],'you',62,520);tadd('main',M(99,ph),e_,112+z_[1]+16,s,'slide')
b,z_=big_bar(S1,900,'MORE OPTIONS',ACC['1'],124);tadd('main',M(100,"it's"),M(103)-.05,112,b)
t0=M(100,'range');t9=M(101,end=True)
for i,e in enumerate(EX):
    f=LNF[e[1]];tx=(e[4][0].upper()+e[4][1:]);u0=t0+(t9-t0)*i/12;s,_,_=lb('',tx,tx,ACC[f],'note',64,fitw(tx,64,''));tadd('main',u0,t0+(t9-t0)*(i+1)/12 if i<11 else M(103)-.05,112+z_[1]+16,s,'slide')
s,_,_=lb('NEXT','Use them in your next conversation','next conversation',ACC['1'],'you',60,W1);tadd('main',M(103),M(104)-.05,190,s,'slide')
b,_=big_bar(S1,W1,'',ACC['1'],124,('12 NEW DIALOGUE','OPTIONS'));tadd('main',M(104,'12'),M(105)-.05,112,b)
TCAP={}
for p,W in(('hook',WH),('main',WM)):
    C=chunks(W,24);o=[]
    for i,c in enumerate(C):
        a=c[0]['s']-.05;b=c[-1]['e']+.35
        if i+1<len(C):b=min(b,C[i+1][0]['s']-.05)
        for h in D[p]['items']:
            if h['k'] in('hold','travel') and a<h['o']/30<b:b=h['o']/30
        o.append((a,b,c))
    TCAP[p]=o
MASK=np.clip((np.arange(TH)-(Y0-10))/150.,0,1)[:,None,None].astype(np.float32);MASK=MASK*MASK*(3-2*MASK)
SHADE=(1-.42*np.clip(1-(np.arange(TH)-430)/190.,0,1))[:,None,None].astype(np.float32);SHADE[640:]=1
HXT={'4':.443,'3':.40,'2':.415,'1':.452}
def hx(f,t):return HXT[f]
def base(fr,src,z):
    """whole-screen 9:16: camera crop low in the frame, the same background stretched up behind the graphics"""
    cw=CWs/z;ch=VH/z;x=cl(TX(src),cw/2,VW-cw/2)-cw/2;y=cl(.0*VH+(VH-ch)*.16,0,VH-ch)
    m=np.float32([[SC*z,0,-x*SC*z],[0,SC*z,Y0-y*SC*z]]);a=cv2.warpAffine(fr,m,(TW,TH),flags=cv2.INTER_AREA if z<1.01 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    top=a[Y0:Y0+300];s=cv2.resize(top,(135,90));s=cv2.GaussianBlur(s[::-1],(0,0),7);bg=cv2.resize(s,(TW,Y0+150),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    o=a.astype(np.float32);n=Y0+150;o[:n]=o[:n]*MASK[:n]+bg[:n]*(1-MASK[:n]);o*=SHADE;return np.clip(o,0,255).astype(np.uint8)
CUR=[None]
def TX(src):return CUR[0] if CUR[0] is not None else HXT[src]*VW
TRK=json.load(open('track.json'))
def track(f,a):
    P=TRK[f];t=a/30;i=min(len(P)-1,max(0,int(t*2)));j=min(len(P)-1,i+1);u=cl(t*2-i);return (P[i]*(1-u)+P[j]*u)*VW
TZ={'W':(1.0,1.03),'M':(1.09,1.11),'C':(1.17,1.19),'I':(1.0,1.09),'O':(1.12,1.03),'MC':(1.13,1.15)}
def tz(p,f):
    for o,n,k,s in SHOT[p]:
        if o<=f<o+n:
            u=(f-o)/max(1,n)
            if k[0]=='H':return TZ[k[1:]][1]*(1+.02*u)
            a,b=TZ[k];return a+(b-a)*u
    return 1.
@lru_cache(None)
def hookcard(k,acc):
    Ls=TTS[k][2];z=min(fitz(x.upper(),BI,128,900) for x in Ls);im=Image.new('RGBA',(1040,340),(0,0,0,0));y=10
    for i,x in enumerate(Ls):
        x=x.upper();w=int(tl(x,BI,z)+100);h=int(z*1.18);b=bar(w,h,(acc if i else (255,255,255))+(255,),28);d=ImageDraw.Draw(b);txt(d,50,h/2+2,x,BI,z,INK,'lm');im.alpha_composite(b,(int(520-w/2+(-18 if i==0 else 18)),y));y+=h+10
    return arr(im.crop((0,0,1040,y)))
def tov(fr,k,p,f,tt,tail=None,hold=False,last=False):
    acc=ACC[LNF[next(i['line'] for i in D[p]['items'] if i['o']<=f<i['o']+i['n'])]]
    if tail is not None:
        a,b_=CTA.get(k,('MORE NATURAL ENGLISH','Full lesson on YouTube'));b,z_=big_bar(S1,min(W1,tl(a,BI,110)+110),a,acc,110);s,sz,_=lb('',b_,None,acc,'note',62,fitw(b_,62,''))
        q=cl(tail/.15);put(fr,b,540-z_[0]/2+(1-eo(tail/.3))*60,140,q);put(fr,s,540-sz[0]/2+(1-eo((tail-.12)/.3))*60,140+z_[1]+18,cl((tail-.12)/.15));return
    HE=2.5
    if tt<HE:
        sp=hookcard(k,acc);put(fr,sp,20,120,min(1,cl((HE-tt)/.2)))
    else:
        t=f/30
        for e in TE.get(p,[]):
            if not e['t0']<=t<e['t1']:continue
            u=min(t-e['t0'],tt-HE);o=min(cl(u/.12),cl((e['t1']-t)/.1));sp=e['sp'];h,w=sp[1].shape[:2];x=e['cx']-w/2;y=e['y']
            if e['an']=='slide':x+=(1-eo(u/.26))*60
            elif u<.24:
                kk=.86+.14*eb(u/.24);w2,h2=int(w*kk),int(h*kk);sp=(cv2.resize(sp[0],(w2,h2)),cv2.resize(sp[1],(w2,h2))[...,None]);x+=(w-w2)/2;y+=(h-h2)/2
            if e.get('dim') and t>=e['dim']:o*=1-.62*cl((t-e['dim'])/.25)
            put(fr,sp,x,y,o)
            if e.get('strike') and t>=e['strike'] and o>.9:
                gx,Ls,lh,z=e['geo'];q=eo((t-e['strike'])/.3);yy=int(y+19+z*.52);cv2.line(fr,(int(x+gx-6),yy),(int(x+gx-6+(Ls[0]+12)*q),yy),RED,6,cv2.LINE_AA)
        for a,b,cx,cy in TQ:
            if p=='main' and a<=t<b:
                u=t-a;kk=int(u);r=88;sz=r*2+16;im=Image.new('RGBA',(sz*2,sz*2),(0,0,0,0));d=ImageDraw.Draw(im);q=r*2;d.ellipse([sz-q,sz-q,sz+q,sz+q],fill=INK+(238,));d.arc([sz-q+28,sz-q+28,sz+q-28,sz+q-28],-90,-90+360*(1-(u-kk)),fill=acc+(255,),width=28);im=im.resize((sz,sz),Image.LANCZOS);txt(ImageDraw.Draw(im),sz/2,sz/2,str(3-kk),BI,120,WHITE,'mm');put(fr,arr(im),cx-sz/2,cy-sz/2,cl(u/.12))
    t=f/30
    for a,b,c in TCAP[p]:
        if a<=t<b:
            if t-tt<c[-1]['e'] and k in ST:c2=[dict(w) for w in c if w['e']>t-tt+.12] or c;c=[dict(c2[0],w=c2[0]['w'][0].upper()+c2[0]['w'][1:])]+c2[1:] if len(c2)<len(c) else c   # words cut off the front
            i=max([j for j,w in enumerate(c) if w['s']-.04<=t] or [0]);sp,(w,h)=cap(S1,tuple(q['w'] for q in c),i,78,acc,960);put(fr,sp,540-w/2,CAPY-h*.62);break
CAPY=560
def comp(raw,k,p,f,tt,hold=False,tail=None):
    it=place(p,f)[1];s=it.get('f');a=None
    if it['k']=='seg':a=it['a']+f-it['o']
    else:
        i=place(p,f)[0];q=D[p]['items'][i-1];s=q['f'];a=q['a']+q['n']-1
    CUR[0]=track(s,a);z=tz(p,f)*(1+(.0 if tail is None else .03*tail/1.5));fr=tweak(base(raw,s,z))
    if hold:fr=(fr*(1-.22*cl((f-it['o'])/8))).astype(np.uint8)
    tov(fr,k,p,f,tt,tail);return fr
def tstill(k,t):
    n=round(t*30);c=0
    for p,a,b in rng(k):
        if n-c<b-a:f=a+n-c;i,it=place(p,f);return comp(rawat(p,i,f),k,p,f,n/30,it['k']=='hold')
        c+=b-a
    f=b-1;i,it=place(p,f);return comp(rawat(p,i,f),k,p,f,n/30,tail=(n-c)/30)
def trender(k):
    out=f'r/t{k}.mp4';enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-maxrate','18M','-bufsize','30M','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE);n=0;last=None
    for p,a,b in rng(k):
        src=None;cur=None
        for f in range(a,b):
            i,it=place(p,f)
            if it['k']=='seg':
                if cur!=i:
                    pv=D[p]['items'][i-1] if i else None
                    if not(src and pv and cur==i-1 and pv['k']=='seg' and pv['a']+pv['n']==it['a'] and pv['f']==it['f']):
                        if src:src.close()
                        src=Src(it['f'],it['a']+f-it['o'])
                    cur=i
                r=src.read();last=r if r is not None else last
            enc.stdin.write(comp(last,k,p,f,n/30,it['k']=='hold').tobytes());n+=1
        if src:src.close()
    for j in range(TAIL):enc.stdin.write(comp(last,k,p,b-1,n/30,tail=j/30).tobytes())
    enc.stdin.close();enc.wait();print('ok',k,n+TAIL,flush=True)
if __name__=='__main__':
    if sys.argv[1]=='render':
        for k in sys.argv[2:]:trender(int(k))
    else:
        from concurrent.futures import ProcessPoolExecutor
        A=[a.split(':') for a in sys.argv[3:]]
        with ProcessPoolExecutor(2) as ex:R_=list(ex.map(tstill,[int(a[0]) for a in A],[float(a[1]) for a in A]))
        c=8;w,h=270,480;o=Image.new('RGB',(c*w,-(-len(R_)//c)*h))
        for i,r in enumerate(R_):o.paste(Image.fromarray(r).resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
        o.save(sys.argv[2],quality=90)
