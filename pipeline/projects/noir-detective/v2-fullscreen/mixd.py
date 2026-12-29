"""Calm mix for the Detective TikToks: voice + low Mixkit 584 bed + real clock/bell only on key moments, solved per event."""
import json,subprocess,numpy as np,wave,sys
from concurrent.futures import ProcessPoolExecutor
S='/tmp/claude-0/s/749570254930/scratchpad/';B=S+'v11/';SR=48000
D=json.loads(open(B+'g/data.js').read()[12:].rstrip().rstrip(';'));C=D['C'];TT=json.load(open(B+'tt.json'));HF=8950;HL=150;TAIL=48
def ma(x,k):
    c=np.cumsum(np.concatenate([[0],x]).astype(np.float64));h=k//2;i=np.arange(len(x));a=np.clip(i-h,0,len(x));b=np.clip(i+k-h,0,len(x));return ((c[b]-c[a])/np.maximum(b-a,1)).astype(np.float32)
def ld(f,af=None):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx/';nz=lambda w:w/np.abs(w).max()
fl=lambda hp,lp:f'highpass=f={hp},lowpass=f={lp},afade=t=in:d=0.005'
BELL=nz(ld(X+'ding/fs-571513-soft-notifications-bell-ding-d.ogg',fl(180,10000)));SEC=nz(ld(X+'whoosh/fs-169867-swoosh.ogg',fl(250,9000)));SEC=SEC[:int(.9*SR)].copy();SEC[-16800:]*=np.linspace(1,0,16800)
CLK=nz(ld(S+'sfxmk/988.mp3',fl(250,9000)));CLK=CLK[max(0,int(np.argmax(np.abs(CLK)>.3))-480):]
CLK=CLK[:int(4.95*SR)].copy();CLK[-9600:]*=np.linspace(1,0,9600)
V=ld(B+'voice.wav');M=ld(S+'mus/m584.mp3');M/=np.sqrt((M[SR*10:SR*120]**2).mean())
EV={1:[('w',15.0),('b',C['sid_e']+.1)],2:[('b',C['tpron_e']+.08),('b',C['noext_e']+.08)],3:[('b',C['dpron_e']+.06),('b',C['down_e']+.9)],4:[('w',176.9),('b',C['ipr_e']+.75),('b',C['correct_e']+.95)],
 5:[('b',C['liked_e']+1.0),('b',C['lived_e']+.95),('b',C['rall_e']+.1)],6:[('w',272.2),('c',HF/30)]+[('b',x+.08) for x in (302.0,303.6,305.35,307.1,C['a5']+.6,C['a6']+.6)],7:[('b',C['three2_e']+.9)]}
def mix(k):
    c=TT[k-1];A,Z=c['a'],c['b'];v=V[A*1600:Z*1600].copy();f=960;v[:f]*=np.linspace(0,1,f);v[-f:]*=np.linspace(1,0,f);hold=k==6
    if hold:h=(HF-A)*1600;v=np.concatenate([v[:h],np.zeros(HL*1600,np.float32),v[h:]])
    v=np.concatenate([v,np.zeros(TAIL*1600,np.float32)]);L=len(v);mp=lambda t,kind='b':int((t-A/30)*SR)+(HL*1600 if hold and (t>HF/30+.01) else 0)
    env=ma(np.abs(v),2400);vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean());vp=np.percentile(np.abs(v[:L//2400*2400].reshape(-1,2400)).max(1),95)
    m=M[SR*(4+k*3):SR*(4+k*3)+L].copy();duck=ma(1-.55*np.clip(env/(np.percentile(env,90)+1e-9),0,1),SR);lvl=np.full(L,10**(-24/20),np.float32)
    if hold:lvl[h:h+HL*1600]=10**(-21/20)
    bed=m*vr*ma(lvl,SR//3)*duck;bed[:SR//2]*=np.linspace(0,1,SR//2);bed[-2*SR:]*=np.linspace(1,0,2*SR);out=v+bed;base=out.copy();ev=[]
    def sb(s):P=np.abs(np.fft.rfft(s))**2;f=np.fft.rfftfreq(len(s),1/SR);q=np.cumsum(P)/P.sum();lo=max(200,f[np.searchsorted(q,.2)]);return lo,max(lo*3,min(9000,f[np.searchsorted(q,.8)]))
    def bm(x,lo,hi):Y=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);Y[(f<lo)|(f>hi)]=0;return np.fft.irfft(Y,len(x))
    rep=[]
    for kd,t in EV[k]:
        s,tg,flr=dict(b=(BELL,4.5,-17),w=(SEC,3,-19),c=(CLK,3,-15))[kd];i=mp(t)
        if kd in 'bw':   # land in the quietest spot of the next half second
            cs=np.concatenate([[0],np.cumsum(v.astype(np.float64)**2)]);off=int(np.argmax(np.abs(SEC))) if kd=='w' else 0;js=np.arange(i,min(i+int((.75 if hold and kd=='b' else .5 if kd=='b' and k<5 else 1.0)*SR),L-9600),480);i=max(0,int(js[np.argmin(cs[js+9600]-cs[js])])+(4800 if kd=='w' else 0)-off)
            if kd=='b':
                q=np.where((cs[js+9600]-cs[js])/9600<(.14*vr)**2)[0]
                if len(q):i=int(js[q[0]])   # first real gap after the word
        w=min(int(.35*SR),len(s),L-i);pk=max(0,int(np.argmax(np.abs(s)))-w//2) if kd=='w' else 0;i0=i;i=i+pk;S0=s;s=s[pk:];w=min(w,len(s));lo,hi=sb(s[:w]);rb=np.sqrt((bm(base[i:i+w],lo,hi)**2).mean())+1e-9;rx=np.sqrt((bm(s[:w],lo,hi)**2).mean())+1e-9
        g=max(rb*np.sqrt(10**(tg/10)-1)/rx,vp*10**(flr/20));vpk=np.abs(v[max(0,i-SR*2):i+SR*2]).max()+1e-9;g=min(g,.42*vpk);n=min(len(S0),L-i0);out[i0:i0+n]+=S0[:n]*g
        l=20*np.log10(np.sqrt((bm(out[i:i+w],lo,hi)**2).mean())/rb);rep.append(f'{kd}@{i/SR:.1f}s +{l:.1f}dB pk{20*np.log10(g/vpk):.0f}')
    y=(np.clip(out,-1,1)*32767).astype(np.int16);o=wave.open(f'a{k}.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
    subprocess.run(['python3',S+'norm.py',f'a{k}.wav',f'n{k}.wav','-14'],check=True);return f'{k} {L/SR:.2f}s | '+' '.join(rep)
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:
        for x in ex.map(mix,range(1,8)):print(x)
