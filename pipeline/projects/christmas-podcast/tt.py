import json,math,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
argv=sys.argv[1:];sys.argv=['x']
import gfx
from gfx import F,SER,SERI,SERBI,INB,RED,DRED,GRN,GOLD,GOLDL,CREAM,INK,clamp,ease,eback,shadow,tw,spaced,wrap,ticket,marquee,marq_frame,card,sticker,T,WD,KEYW,CH
R=gfx.R;FPS=30;W,H=1080,1920;PH=900
TT={1:dict(a=T('so first')-0.15,b=T('up there')+0.75,title='THE GRINCH',hook='My favourite Christmas movie',name='Grinch'),
    2:dict(a=T('another movie')-0.12,b=T('thoroughly')+1.7,title='DIE HARD',hook='Die Hard IS a Christmas movie',name='Die_Hard'),
    3:dict(a=T('now elf')-0.12 if False else T('trip down')-1.6,b=T('recipe')+1.25,title='ELF',hook='8 phrases to talk about Elf',name='Elf')}
# background panel
def panel_bg():
    y=np.linspace(0,1,PH)[:,None];x=np.linspace(-1,1,W)[None,:]
    base=np.array(DRED,np.float32)*(0.75+0.35*(1-y))*(1-0.25*x**2)[...,None] if False else None
    a=np.zeros((PH,W,3),np.float32)
    for c in range(3): a[...,c]=DRED[c]*(0.7+0.45*(1-y))*(1-0.3*x**2)
    # velvet stripes
    a*= (0.93+0.07*np.sin(np.linspace(0,60*math.pi,W)))[None,:,None]
    return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
BG=panel_bg()
def small(el,s):im,p=el;return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS),int(p*s)
FC=F(INB,64)
def caps(ov,t):
    cur=None
    for i,c in enumerate(CH):
        t0=WD[c[0]]['s']-0.06;t1=min(WD[c[-1]]['e']+0.5,WD[CH[i+1][0]]['s']-0.06) if i+1<len(CH) else WD[c[-1]]['e']+0.8
        if t0<=t<t1: cur=c;break
    if not cur: return
    d=ImageDraw.Draw(ov);ws=[WD[j]['w'] for j in cur]
    lines=[[]];
    for j,s in zip(cur,ws):
        test=' '.join(WD[k]['w'] for k in lines[-1]+[j])
        if d.textlength(test,font=FC)>960 and lines[-1]: lines.append([])
        lines[-1].append(j)
    started=[j for j in cur if WD[j]['s']-0.03<=t];last=started[-1] if started else None
    y=PH-60-len(lines)*40
    for ln in lines:
        sp=d.textlength(' ',font=FC);wl=[d.textlength(WD[j]['w'],font=FC) for j in ln];x=(W-sum(wl)-sp*(len(ln)-1))/2
        for j,w_ in zip(ln,wl):
            key=j in KEYW;act=j==last and t<WD[j]['e']+0.3
            d.text((x,y-(6 if act else 0)),WD[j]['w'],font=FC,fill=GOLDL if key else ((255,255,255) if act else (230,220,205)),stroke_width=8,stroke_fill=(30,12,8));x+=w_+sp
        y+=80
def build(n):
    c=TT[n];a,b=c['a'],c['b'];EL=[]
    tk=[(t,k,wd,df) for (t,k,wd,df) in gfx.times if a<=t<b]
    for i,(t,k,wd,df) in enumerate(tk):
        nxt=tk[i+1][0] if i+1<len(tk) else b
        EL.append(dict(t0=t,t1=min(max(nxt-0.05,t+2.2),b),im=small(ticket(k,wd,df),0.92),x=540,y=300,kind='ticket'))
    m=marquee('NOW SHOWING',c['title'],w=980)
    EL.append(dict(t0=a,t1=b+2,dyn=m,x=540,y=30,kind='marqs'))
    # hook text
    f=F(SERBI,84);hl=wrap(c['hook'],f,900);hh=len(hl)*100+60;him=Image.new('RGBA',(1000,hh),(0,0,0,0));hd=ImageDraw.Draw(him)
    hd.rounded_rectangle([0,0,999,hh-1],40,fill=CREAM+(255,))
    for i,l in enumerate(hl): hd.text((500,50+i*100),l,font=f,fill=INK,anchor='mt')
    EL.append(dict(t0=a,t1=a+2.6,im=shadow(him),x=540,y=380,kind='pop'))
    if n==1: EL.append(dict(t0=T('what is my')-0.1,t1=T('what is my')+3.6,im=small(card(['What is my favourite Christmas movie?'],'THE QUESTION'),0.85),x=540,y=330,kind='pop'))
    if n==2: EL.append(dict(t0=a+2.7,t1=a+5.5,im=sticker('Yes, it counts!',-4),x=540,y=420,kind='stick'))
    # end CTA
    cta=card(['Your turn: what\'s YOUR favourite Christmas movie?'],'COMMENT BELOW',w=980,accent=GRN)
    EL.append(dict(t0=b,t1=b+2.0,im=small(cta,0.92),x=540,y=290,kind='pop'))
    return a,b,EL
def place(ov,e,t,tl):
    if not(e['t0']<=t<e['t1']):return
    u=t-e['t0'];out=clamp((e['t1']-t)/0.22);k=e['kind']
    if k=='marqs':
        im,pad=marq_frame(e['dyn'],t,e['t0']);s=0.8
        im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS);pad=int(pad*s);a_=1
    else: im,pad=e['im']
    s=1;dx=0;a_=out
    if k=='pop': s=0.75+0.25*eback(u/0.35);a_*=clamp(u/0.12)
    elif k=='ticket': dx=-700*(1-ease(u/0.35));a_*=clamp(u/0.12)
    elif k=='stick': s=1.3-0.3*eback(u/0.3);a_*=clamp(u/0.1)
    if s!=1: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BILINEAR)
    if a_<1: im=im.copy();im.putalpha(im.split()[3].point(lambda v:int(v*a_)))
    x=int(e['x']-im.width/2+dx);y=int(e['y']-pad*s)
    ov.alpha_composite(im.crop((max(0,-x),max(0,-y),im.width,im.height)),(max(0,x),max(0,y)))
import random
random.seed(5);FLK=[(random.random()*W,random.random()*PH,random.uniform(2,6),random.uniform(30,80),random.random()*6.3) for _ in range(45)]
def render(n,preview=None):
    a,b,EL=build(n);f0=round(a*FPS);f1=round(b*FPS);tail=60;N=f1-f0+tail
    dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{f0/FPS:.4f}','-i',R+'base.mp4','-frames:v',str(f1-f0),'-vf','crop=1540:1440:356:0,scale=1080:1010:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    out=R+f'tt{n}.mp4'
    enc=None if preview else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    last=None;fr=0
    for i in range(N):
        t=a+i/FPS
        if i<f1-f0:
            raw=dec.stdout.read(1080*1010*3)
            if len(raw)==1080*1010*3: last=Image.frombytes('RGB',(1080,1010),raw)
        if preview is not None and i not in preview: continue
        fr_=Image.new('RGBA',(W,H),(0,0,0,255));fr_.alpha_composite(BG,(0,0))
        face=last.copy()
        if i>=f1-f0: face=face.filter(ImageFilter.GaussianBlur(min(12,(i-(f1-f0))*0.6)))
        fr_.paste(face,(0,PH+10))
        d=ImageDraw.Draw(fr_);d.rectangle([0,PH,W,PH+10],fill=GOLD)
        for x0,y0,r,v,ph in FLK:
            yy=(y0+v*t)%PH;xx=x0+20*math.sin(t+ph);d.ellipse([xx-r,yy-r,xx+r,yy+r],fill=(255,255,255,120))
        for e in EL: place(fr_,e,t,None)
        if t<b: caps(fr_,t)
        if preview is not None: fr_.convert('RGB').resize((360,640)).save(R+f'../w/tt{n}_{i}.jpg');continue
        enc.stdin.write(fr_.convert('RGB').tobytes())
    if enc: enc.stdin.close();enc.wait()
    json.dump(dict(a=a,b=b,tail=tail),open(R+f'tt{n}.json','w'))
if __name__=='__main__':
    if argv and argv[0]=='prev':
        for n in (1,2,3): render(n,preview={30,150,400,900,(round(TT[n]['b']*30)-round(TT[n]['a']*30))+20})
    else:
        for n in map(int,argv): render(n)
