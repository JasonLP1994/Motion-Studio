import sys;sys.argv=['x']
from lib import *
import subprocess
def grab(f,t):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f'src/s{f}.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout;return np.frombuffer(r,np.uint8).reshape(2160,3840,3).copy()
S=1.5
def th(f,t,z,hx,draw,out):
    fr=grab(f,t);x=min(1-1/z,max(0,hx-.31/z));y=max(0,.45-.5/z);fr=cv2.warpAffine(fr,np.float32([[z,0,-x*3840*z],[0,z,-y*2160*z]]),(3840,2160),flags=cv2.INTER_CUBIC)
    g=np.linspace(1,.55,3840)[None,:,None];fr=np.clip((fr*g-128)*1.08+132,0,255).astype(np.uint8);draw(fr);Image.fromarray(fr).resize((1920,1080),Image.LANCZOS).save(out,quality=93)
def A(fr):
    a=ACC['4'];b,z=big_bar(S,1130,'YOU SOUND',(255,255,255),270);put(fr,b,1370*S,230*S);y=230+z[1]/S+16
    b,z=big_bar(S,1130,'LIKE AN NPC',a,290);put(fr,b,1370*S,y*S)
    s,z2,g=line_bar(S,900,'NPC','I understand.',None,a,'npc',104);put(fr,s,1430*S,(y+z[1]/S+30)*S)
def B(fr):
    a=ACC['3'];s,z,g=line_bar(S,1060,'NPC','I understand.',None,a,'npc',150);put(fr,s,1420*S,260*S);x,L,lh,zz=g;yy=int(260*S+19*S+zz*.52);cv2.line(fr,(int(1420*S+x-14),yy),(int(1420*S+x+L[0]+20),yy),RED,20,cv2.LINE_AA)
    b,z2=big_bar(S,1060,'I GET IT',(92,255,140),330);put(fr,b,1420*S,260*S+z[1]+26*S)
th('4',19.0,1.22,.45,A,'w/thA.jpg');th('3',24.4,1.22,.41,B,'w/thB.jpg')
im=Image.new('RGB',(1920,540))
for i,q in enumerate('AB'):im.paste(Image.open(f'w/th{q}.jpg').resize((960,540)),(i*960,0))
im.save('w/th.jpg')
