import numpy as np,json,subprocess,wave,re
SR=48000;Pp='/tmp/claude-0/s/749570254930/scratchpad/v14/p/';O='/home/user/motion_graphics/'
vs=np.load('vs.npy');v=np.load('vraw.npy');lv=json.load(open('lv.json'));vr=lv['vr'];vp=lv['vp']
def load(f,af=None):
    a=['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar','48000','-f','f32le','-'];return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32).copy()
def ma(x,k):
    c=np.cumsum(np.concatenate([[0],x]).astype(np.float64));h=k//2;i=np.arange(len(x));a=np.clip(i-h,0,len(x));b=np.clip(i+k-h,0,len(x));return ((c[b]-c[a])/np.maximum(b-a,1)).astype(np.float32)
m=load('/tmp/claude-0/s/749570254930/scratchpad/mus/m584.mp3');m=m/np.sqrt((m[SR*10:SR*120]**2).mean());m=m[SR:len(m)-SR*3]
REF=np.percentile(ma(np.abs(v),2400),90)
def bed(voice,start=0):
    L=len(voice);XF=SR*6;b=np.zeros(L+start+len(m),np.float32);p=0
    while p<L+start:
        g=np.ones(len(m),np.float32);g[:XF]=np.linspace(0,1,XF) if p else 1;g[-XF:]=np.linspace(1,0,XF);b[p:p+len(m)]+=m*g;p+=len(m)-XF
    d=ma(1-0.55*np.clip(ma(np.abs(voice),2400)/REF,0,1),SR);return b[start:start+L]*vr*10**(-23/20)*d
def cut(x,f0,f1):
    y=x[f0*1600:f1*1600].copy();k=480;y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);return y
def fades(b,i,o):
    b[:int(i*SR)]*=np.linspace(0,1,int(i*SR));b[-int(o*SR):]*=np.linspace(1,0,int(o*SR));return b
def save(x,f):
    y=(np.clip(x,-1,1)*32767).astype(np.int16);w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes());w.close()
    j=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',j)[-1])
    # -3 dB when a mono file is upmixed to stereo pairs is measured by ebur128 as +3: account for it
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'volume={-14-I}dB,alimiter=limit=0.89:attack=3:release=60:level=false,aformat=channel_layouts=stereo','-ar','48000',f.replace('.wav','_n.wav')],check=True)
def rec(f,hp,lp):x=load(f,f'highpass=f={hp},lowpass=f={lp},afade=t=in:d=0.005');return x/np.abs(x).max()
# ---- YouTube
A,B,C0,E5=169,525,633,5581;B2=166
mini=np.zeros(255*1600,np.float32)
clk=rec('/tmp/claude-0/s/749570254930/scratchpad/sfxmk/988.mp3',250,9000);clk=clk[max(0,int(np.argmax(np.abs(clk)>0.3))-480):][:int(3.2*SR)]
mini[3*SR:3*SR+len(clk)]+=clk[:len(mini)-3*SR]*vp*10**(-15/20)
bell=rec('/home/user/motion-studio/.claude/skills/sound-effects/sfx/ding/fs-571513-soft-notifications-bell-ding-d.ogg',180,10000);mini[int(6.02*SR):int(6.02*SR)+len(bell)]+=bell*vp*10**(-9/20)
hook=cut(vs,A,B);hv=cut(v,A,B)
main=np.concatenate([cut(vs,0,B2),cut(vs,C0,E5),mini,cut(vs,E5,15938)]);mv=np.concatenate([cut(v,0,B2),cut(v,C0,E5),mini*0,cut(v,E5,15938)])
hook+=fades(bed(hv),0.5,0.4);main+=fades(bed(mv,start=20*SR),1.0,3.5)
save(np.concatenate([hook,main]),'yt9.wav');json.dump(len(hook),open('hooklen.json','w'))
print('hook',len(hook)/SR,'main',len(main)/SR)
# ---- TikToks
for n in range(1,10):
    j=json.load(open(Pp+f'tt{n}.json'));f0=round(j['a']*30);f1=round(j['b']*30)
    x=np.concatenate([cut(vs,f0,f1),np.zeros(48*1600,np.float32)]);y=np.concatenate([cut(v,f0,f1),np.zeros(48*1600,np.float32)])
    save(x+fades(bed(y),0.3,1.4),f'tt9_{n}.wav')
print('ok')
