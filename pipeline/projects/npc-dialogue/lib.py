"""Shared drawing kit: open-world 'dialogue options' look (original artwork, no game assets)."""
import numpy as np,cv2,math,json,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
cv2.setNumThreads(1)
R='/tmp/claude-0/s/749570254930/scratchpad/v17/'
BI=R+'fonts/BarlowCondensed-BlackItalic.ttf';SB=R+'fonts/BarlowCondensed-SemiBold.ttf'
ACC={'4':(255,72,170),'3':(48,222,255),'2':(255,186,44),'1':(92,255,140)}
LOC={'4':('PENTHOUSE','Quick replies'),'3':('GARAGE','Decisions and opinions'),'2':('ROOFTOP','Idioms in context'),'1':('MISSION CONTROL','The quiz')}
INK=(13,10,26);WHITE=(255,255,255);GREY=(176,172,194);RED=(255,70,84)
F=lru_cache(None)(lambda p,z:ImageFont.truetype(p,max(6,int(round(z)))))
cl=lambda x,a=0.,b=1.:min(b,max(a,x))
eo=lambda x:1-(1-cl(x))**3
def eb(x):x=cl(x);c=1.4;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def tl(s,p,z):return F(p,z).getlength(s)
def wrap(s,p,z,mw):
    out=[];cur=''
    for w in s.split():
        c=(cur+' '+w).strip()
        if tl(c,p,z)<=mw or not cur:cur=c
        else:out.append(cur);cur=w
    out.append(cur)
    if len(out)==2:   # balance two lines
        ws=s.split();best=min(range(1,len(ws)),key=lambda i:max(tl(' '.join(ws[:i]),p,z),tl(' '.join(ws[i:]),p,z)));out=[' '.join(ws[:best]),' '.join(ws[best:])]
    return out
def fitz(s,p,z,mw):
    while tl(s,p,z)>mw:z-=1
    return z
def arr(im):
    """RGBA PIL -> (premultiplied float32 rgb, inverse alpha)"""
    a=np.asarray(im).astype(np.float32);al=a[...,3:]/255;return a[...,:3]*al,1-al
def put(fr,sp,x,y,al=1.):
    rgb,ia=sp;h,w=rgb.shape[:2];x=int(round(x));y=int(round(y));H,W=fr.shape[:2]
    x0=max(0,-x);y0=max(0,-y);x1=min(w,W-x);y1=min(h,H-y)
    if x1<=x0 or y1<=y0 or al<=0:return
    d=fr[y+y0:y+y1,x+x0:x+x1];c=rgb[y0:y1,x0:x1];i=ia[y0:y1,x0:x1]
    if al<1:c=c*al;i=1-(1-i)*al
    d[:]=(d*i+c).astype(np.uint8)
def skew(w,h,k):return [(k,0),(w,0),(w-k,h),(0,h)]
SSA=2
def bar(w,h,fill,k,edge=None,ew=0):
    im=Image.new('L',(int(w)*SSA,int(h)*SSA),0);ImageDraw.Draw(im).polygon([(a*SSA,b*SSA) for a,b in skew(w-1,h-1,k)],fill=255);m=im.resize((int(w),int(h)),Image.LANCZOS)
    o=Image.new('RGBA',(int(w),int(h)),fill[:3]+(0,));o.putalpha(m.point(lambda v:int(v*(fill[3] if len(fill)>3 else 255)/255)))
    if edge:
        im=Image.new('L',(int(w)*SSA,int(h)*SSA),0);ImageDraw.Draw(im).polygon([(a*SSA,b*SSA) for a,b in [(k,0),(k+ew,0),(ew,h-1),(0,h-1)]],fill=255);e=Image.new('RGBA',o.size,edge+(0,));e.putalpha(im.resize(o.size,Image.LANCZOS));o.alpha_composite(e)
    return o
def txt(d,x,y,s,p,z,col,a='ls',**k):d.text((x,y),s,font=F(p,z),fill=col,anchor=a,**k)
def rich(d,x,y,s,p,z,col,hot,acc):
    """draw s with the phrase `hot` in the accent colour"""
    i=s.lower().find(hot.lower()) if hot else -1
    for part,c in ([(s,col)] if i<0 else [(s[:i],col),(s[i:i+len(hot)],acc),(s[i+len(hot):],col)]):
        txt(d,x,y,part,p,z,c);x+=tl(part,p,z)
@lru_cache(400)
def line_bar(S,w,tag,text,hot,acc,kind,z=58):
    """kind: npc | you | them | note"""
    k=22*S;tz=36*S;z=z*S;tw=tl(tag,BI,tz)+34*S if tag else 0;px=44*S
    L=wrap(text,SB,z,w*S-px*2-tw-(16*S if tag else 0));lh=z*1.06;h=len(L)*lh+38*S
    acc_=acc if kind!='npc' else (120,116,140)
    o=bar(w*S,h,INK+(226,),k,acc_,10*S);d=ImageDraw.Draw(o)
    if tag:
        th=54*S;ty=(h-th)/2;c=bar(tw,th,(acc if kind=='you' else (120,116,140) if kind in('npc','them') else (70,64,96))+(255,),10*S);o.alpha_composite(c,(int(px-6*S),int(ty)));txt(d,px-6*S+tw/2,ty+th/2,tag,BI,tz,INK if kind!='note' else WHITE,'mm')
    x=px+(tw+16*S if tag else 0)
    for i,l in enumerate(L):
        y=19*S+lh*i+z*.80
        # hot phrase may straddle the wrap: colour it word by word
        if hot:
            H=set(re.findall(r"[\w'’]+",hot.lower()));full=' '.join(L).lower();a=full.find(hot.lower());pos=len(' '.join(L[:i]))+(1 if i else 0);cx=x
            for wd in l.split():
                j=pos;c=acc if a>=0 and a<=j+ (1 if wd[0] in '“"' else 0)<a+len(hot) else WHITE
                txt(d,cx,y,wd,SB,z,c);cx+=tl(wd+' ',SB,z);pos+=len(wd)+1
        else:txt(d,x,y,l,SB,z,GREY if kind=='npc' else WHITE)
    return arr(o),o.size,(x,[tl(l,SB,z) for l in L],lh,z)
@lru_cache(200)
def big_bar(S,w,text,acc,z=150,lines=None):
    k=30*S;L=lines or (text,);zz=min(fitz(l,BI,z*S,w*S-100*S) for l in L);lh=zz*.92;h=lh*len(L)+44*S
    o=bar(w*S,h,acc+(255,),k);d=ImageDraw.Draw(o)
    for i,l in enumerate(L):txt(d,54*S,22*S+lh*i+zz*.80,l,BI,zz,INK)
    return arr(o),o.size
@lru_cache(200)
def head_bar(S,w,left,n,tot,acc):
    k=16*S;h=58*S;o=bar(w*S,h,INK+(226,),k);d=ImageDraw.Draw(o);txt(d,40*S,h/2,left,BI,46*S,acc,'lm')
    if tot:
        p=(26 if tot>6 else 52)*S;g=8*S;x=w*S-34*S-tot*(p+g)
        for i in range(tot):
            c=bar(p,20*S,(acc if i<n else (92,86,120))+(255,),6*S);o.alpha_composite(c,(int(x),int(h/2-10*S)));x+=p+g
    return arr(o),o.size
@lru_cache(600)
def cap(S,words,hi,z,acc,mw,hot=()):
    """subtitle line, spoken word in the accent colour, no box"""
    s=' '.join(words);zz=fitz(s,SB,z*S,mw*S);w=int(tl(s,SB,zz)+80*S);h=int(zz*1.7);m=Image.new('L',(w,h),0);x0=40*S;y=h*.66
    ImageDraw.Draw(m).text((x0,y),s,font=F(SB,zz),fill=255,anchor='ls',stroke_width=int(5*S))
    sh=m.filter(ImageFilter.GaussianBlur(9*S)).point(lambda v:min(235,int(v*1.25)));o=Image.new('RGBA',(w,h),(0,0,0,0));o.putalpha(Image.fromarray(np.maximum(np.asarray(sh),(np.asarray(m)*.92).astype(np.uint8))));d=ImageDraw.Draw(o);x=x0
    for i,q in enumerate(words):txt(d,x,y,q,SB,zz,acc if i==hi else WHITE);x+=tl(q+' ',SB,zz)
    return arr(o),(w,h)
def tick(d,x,y,s,col,w):d.line([(x,y+s*.55),(x+s*.36,y+s*.9),(x+s,y+s*.1)],fill=col,width=int(w),joint='curve')
def cross(d,x,y,s,col,w):d.line([(x,y),(x+s,y+s)],fill=col,width=int(w));d.line([(x+s,y),(x,y+s)],fill=col,width=int(w))
# ---- captions: chunk words into short lines
BR={'apologizes':'apologises','organizing':'organising','favorite':'favourite','expression':'expression'}
def chunks(words,maxc,fix=True):
    out=[];cur=[]
    for i,w in enumerate(words):
        q=dict(w);b=re.sub(r'[^\w]','',q['w'].lower())
        if b in BR:q['w']=q['w'].replace(q['w'].strip(',.?!'),BR[b])
        cur.append(q);nx=words[i+1] if i+1<len(words) else None;ln=len(' '.join(c['w'] for c in cur))
        if nx is None or nx['n']!=w['n'] or (re.search(r'[.?!]$',q['w'])) or ln+1+len(nx['w'])>maxc or (q['w'][-1]==',' and ln>maxc*.45) or nx['s']-w['e']>.9: out.append(cur);cur=[]
    # avoid a lonely last word
    i=1
    while i<len(out):
        a,b=out[i-1],out[i]
        if len(b)==1 and len(a)>3 and a[-1]['n']==b[0]['n'] and not re.search(r'[.?!]$',a[-1]['w']) and len(b[0]['w'])+len(a[-1]['w'])<maxc: b.insert(0,a.pop())
        i+=1
    return out
