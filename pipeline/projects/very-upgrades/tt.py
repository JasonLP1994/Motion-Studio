import json,math,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
argv=sys.argv[1:]
src=open('/tmp/claude-0/s/749570254930/scratchpad/v14/p/gfx.py').read().split("if __name__=='__main__':")[0]
G={};exec(src,G);globals().update({k:v for k,v in G.items() if not k.startswith('__')})
TW,TH=1080,1920;PH=900
ST3=ST['3'];ST4=ST['4']
TT={1:dict(a=0,b=ST['2']-0.15,hook='Stop saying "very"',name='Stop_Saying_Very'),
 2:dict(a=EV[0][0]-0.15,b=EV[2][0]-0.25,hook='Very tired? Very hungry?',name='Exhausted_Starving'),
 3:dict(a=EV[2][0]-0.15,b=EV[4][0]-0.25,hook='Upgrade "very happy"',name='Delighted_Furious'),
 4:dict(a=EV[4][0]-0.15,b=ST3-0.15,hook='The most British word ever?',name='Freezing'),
 5:dict(a=ST3,b=EV[7][0]-0.25,hook='Sound smarter at work',name='Crucial_Enormous'),
 6:dict(a=EV[7][0]-0.15,b=EV[9][0]-0.25,hook='Never say this to your boss',name='Excellent_Awful'),
 7:dict(a=EV[9][0]-0.15,b=ST4-0.15,hook='Better than "very interesting"',name='Fascinating'),
 8:dict(a=QT[0][0]-0.2,b=QT[4][1]+1.6,hook='Can you upgrade these 5?',name='Quiz_1_to_5'),
 9:dict(a=QT[5][0]-0.2,b=QT[9][1]+1.8,hook='Quiz: 5 work words',name='Quiz_6_to_10')}
def bg():
    y=np.linspace(0,1,PH)[:,None];x=np.linspace(-1,1,TW)[None,:]
    a=np.zeros((PH,TW,3),np.float32)
    a[...,0]=12+70*np.exp(-((x+0.9)**2)*3)*(1-y*0.5)+60*np.exp(-((x-0.9)**2)*3)*(1-y*0.6);a[...,1]=10;a[...,2]=14
    return Image.fromarray(a.clip(0,255).astype(np.uint8)).convert('RGBA')
BG=bg()
FCT=F(INB,62)
def caps_tt(ov,t,y0):
    for h_,n_ in zip(HOLDS,HN):
        if h_<=t<h_+n_: return
    cur=None
    for i,c in enumerate(CH):
        t0=WDC[c[0]]['s']-0.06;t1=min(WDC[c[-1]]['e']+0.5,WDC[CH[i+1][0]]['s']-0.06) if i+1<len(CH) else WDC[c[-1]]['e']+0.8
        if t0<=t<t1: cur=c;break
    if not cur: return
    d=ImageDraw.Draw(ov);lines=[[]]
    for j in cur:
        if d.textlength(' '.join(WDC[k]['w'] for k in lines[-1]+[j]),font=FCT)>980 and lines[-1]: lines.append([])
        lines[-1].append(j)
    started=[j for j in cur if WDC[j]['s']-0.03<=t];last=started[-1] if started else None
    y=y0-len(lines)*76+16
    for ln in lines:
        sp=d.textlength(' ',font=FCT);wl=[d.textlength(WDC[j]['w'],font=FCT) for j in ln];x=(TW-sum(wl)-sp*(len(ln)-1))/2
        for j,l in zip(ln,wl):
            k=re.sub(r"[^a-z]","",WDC[j]['w'].lower());act=j==last and t<WDC[j]['e']+0.3
            fill=GOLD if k in UPW else (RED if k=='very' else ((255,255,255) if act else (222,222,228)))
            d.text((x,y-(6 if act else 0)),WDC[j]['w'],font=FCT,fill=fill,stroke_width=8,stroke_fill=(0,0,0));x+=l+sp
        y+=76
def panel_content(fr,t,n):
    s=FSRC[min(len(FSRC)-1,int(t*FPS))]
    if s==1:
        ov=Image.new('RGBA',(W,H),(0,0,0,0));scene1(ov,t);crop=ov.crop((1500,300,2560,1000)).resize((1060,700))
        fr.alpha_composite(crop,(10,130))
    elif s in(2,3):
        im=screen_main(t,1000,490)
        if im: fr.alpha_composite(im,(40,105))
        for k,(tt_,a_,b_) in NOTES.items():
            if tt_-0.1<=t<min(tt_+3.4,EV[k][3]):
                nim=NOTEIM[k].resize((int(NOTEIM[k].width*0.76),int(NOTEIM[k].height*0.76)));fr.alpha_composite(nim,(int(540-nim.width/2),585))
    else:
        L_=screen_quiz(t,'L',1000,380);R_=screen_quiz(t,'R',1000,330)
        if L_: fr.alpha_composite(L_,(40,110))
        if R_: fr.alpha_composite(R_,(40,505))
def render(n):
    c=TT[n];a,b=c['a'],c['b'];f0=round(a*FPS);f1=round(b*FPS);tail=48
    dec=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{f0/FPS:.4f}','-i',R+'base.mp4','-frames:v',str(f1-f0),'-vf','crop=1290:1206:505:234,scale=1080:1010:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{TW}x{TH}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',R+f'tt{n}.mp4'],stdin=subprocess.PIPE)
    last=None;fh=F(SER,80);hl=wrap(c['hook'],fh,920)
    for i in range(f1-f0+tail):
        t=a+i/FPS
        if i<f1-f0:
            raw=dec.stdout.read(1080*1010*3)
            if len(raw)==1080*1010*3: last=Image.frombytes('RGB',(1080,1010),raw)
        fr=Image.new('RGBA',(TW,TH),(0,0,0,255));fr.alpha_composite(BG)
        face=last if i<f1-f0 else last.filter(ImageFilter.GaussianBlur(min(14,(i-(f1-f0))*0.7)))
        fr.paste(face,(0,PH+10));d=ImageDraw.Draw(fr);d.rectangle([0,PH,TW,PH+10],fill=RED)
        d.text((540,62),'VOCABULARY UPGRADE',font=F(INB,40),fill=GOLD,anchor='mm')
        if t<b: panel_content(fr,t,n)
        if t<a+2.6:
            al=min(1,(t-a)/0.15,(a+2.6-t)/0.2);hh=len(hl)*96+70;him=Image.new('RGBA',(1000,hh),(0,0,0,0));hd=ImageDraw.Draw(him)
            hd.rounded_rectangle([0,0,999,hh-1],40,fill=(255,214,90,255))
            for j,l in enumerate(hl): hd.text((500,48+j*96),l,font=fh,fill=INK,anchor='mt')
            him.putalpha(him.split()[3].point(lambda v:int(v*al)));fr.alpha_composite(him,(40,300))
        if t>=b:
            al=min(1,(t-b)/0.2);cim=Image.new('RGBA',(1000,330),(0,0,0,0));cd=ImageDraw.Draw(cim);cd.rounded_rectangle([0,0,999,329],40,fill=(10,10,14,245))
            cd.text((500,90),'Full lesson on YouTube',font=F(SER,64),fill=WHITE,anchor='mm');cd.text((500,200),'Follow for daily upgrades',font=F(INB,52),fill=GOLD,anchor='mm')
            cim.putalpha(cim.split()[3].point(lambda v:int(v*al)));fr.alpha_composite(cim,(40,280))
        elif t>=a: caps_tt(fr,t,PH-40)
        enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close();enc.wait();json.dump(dict(a=a,b=b,tail=tail),open(R+f'tt{n}.json','w'))
if __name__=='__main__':
    if argv[0]=='prev':
        for n in map(int,argv[1:]):
            c=TT[n];print(n,round(c['a'],1),round(c['b'],1),round(c['b']-c['a'],1))
    else:
        for n in map(int,argv): render(n)
