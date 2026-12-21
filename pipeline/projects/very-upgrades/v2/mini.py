"""Mid-lesson quick check: silent 8.5 s card over a blurred freeze of the last scene-2 frame."""
import subprocess,math
exec(open('gfx2.py').read().split("\nif __name__=='__main__':")[0])
import sys
fr=5575;raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{fr/30:.4f}','-i',P+'base.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
bg=Image.frombytes('RGB',(W,H),raw).filter(ImageFilter.GaussianBlur(28)).point(lambda v:int(v*0.45))
def card(t):
    im=bg.copy().convert('RGBA');d=ImageDraw.Draw(im);a=eback(t/0.4)
    y0=int(230+(1-min(a,1))*400);d.rounded_rectangle([280,y0,2280,y0+980],50,fill=(10,10,14,240),outline=RED,width=8)
    d.text((1280,y0+100),'QUICK CHECK',font=F(INB,84),fill=GOLD,anchor='mm')
    ans=t>=6.0;f=F(SER,120)
    d.text((1280,y0+270),'Someone damaged her car.',font=f,fill=WHITE,anchor='mm')
    l='She was ';w1=d.textlength(l,font=f);wd='furious' if ans else 'very angry';w2=d.textlength(wd,font=f);x=1280-(w1+w2)/2
    d.text((x,y0+420),l,font=f,fill=WHITE,anchor='lm');d.text((x+w1,y0+420),wd,font=f,fill=GOLD if ans else RED,anchor='lm')
    if t<3: d.text((1280,y0+700),'Say a stronger word!',font=F(INB,92),fill=WHITE,anchor='mm')
    elif not ans:
        r=150;cx,cy=1280,y0+720;rem=6-t;d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(60,60,66),width=20);d.arc([cx-r,cy-r,cx+r,cy+r],-90,-90+360*(rem%1),fill=GOLD,width=20)
        d.text((cx,cy),str(int(math.ceil(rem))),font=F(INB,150),fill=WHITE,anchor='mm')
    else:
        s_=0.7+0.3*eback((t-6)/0.35);d.text((1280,y0+680),'FURIOUS',font=F(INB,int(230*s_)),fill=GOLD,anchor='mm');mark(d,1230,y0+810,100,True)
    return im.convert('RGB')
if sys.argv[1]=='prev':
    for t in (1.5,4.4,7): card(t).resize((640,360)).save(f'mini_{t}.jpg')
else:
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','mini.mp4'],stdin=subprocess.PIPE)
    for i in range(255): e.stdin.write(card(i/30).tobytes())
    e.stdin.close();e.wait()
