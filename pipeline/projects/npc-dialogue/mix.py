import subprocess,wave,re
from data import *
SR=48000;Q='/tmp/claude-0/s/749570254930/scratchpad/'
def ma(x,k):
    c=np.cumsum(np.concatenate([[0],x]).astype(np.float64));h=k//2;i=np.arange(len(x));a=np.clip(i-h,0,len(x));b=np.clip(i+k-h,0,len(x));return ((c[b]-c[a])/np.maximum(b-a,1)).astype(np.float32)
def ld(f,af=None):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx/';N1=lambda w:w/np.abs(w).max();fl=lambda hp,lp:f'highpass=f={hp},lowpass=f={lp},afade=t=in:d=0.005'
BELL=N1(ld(X+'ding/fs-571513-soft-notifications-bell-ding-d.ogg',fl(180,10000)));SEC=N1(ld(X+'transition/fs-816262-broomstick-whoosh-3-quiet-okm1.ogg',fl(150,9000)))
CLK=N1(ld(Q+'sfxmk/988.mp3',fl(250,9000)));CLK=CLK[max(0,int(np.argmax(np.abs(CLK)>.3))-480):][:int(3.0*SR)].copy();CLK[-9600:]*=np.linspace(1,0,9600)
V={f:ld(f'a/v{f}.wav') for f in '4321'}
def voice(p):
    o=np.zeros(D[p]['n']*1600,np.float32);I=D[p]['items']
    for i,it in enumerate(I):
        if it['k']!='seg':continue
        x=V[it['f']][it['a']*1600:(it['a']+it['n'])*1600].copy();x=np.pad(x,(0,it['n']*1600-len(x)));k=384
        pv=I[i-1] if i else None;nx=I[i+1] if i+1<len(I) else None
        if not(pv and pv['k']=='seg' and pv['f']==it['f'] and pv['a']+pv['n']==it['a']):x[:k]*=np.linspace(0,1,k)
        if not(nx and nx['k']=='seg' and nx['f']==it['f'] and it['a']+it['n']==nx['a']):x[-k:]*=np.linspace(1,0,k)
        o[it['o']*1600:(it['o']+it['n'])*1600]=x
    return o
VO={p:voice(p) for p in('hook','main')};v=VO['main']
env=ma(np.abs(v),2400);vr=float(np.sqrt((v[env>np.percentile(env,50)]**2).mean()));vp=float(np.percentile(np.abs(v[:len(v)//2400*2400].reshape(-1,2400)).max(1),95));REF=np.percentile(env,90)
M_=ld(Q+'mus/m584.mp3');M_/=np.sqrt((M_[SR*10:SR*120]**2).mean());M_=M_[SR:len(M_)-SR*3]
def bed(vo,start=0,holds=(),db=-24):
    L=len(vo);XF=SR*6;b=np.zeros(L+start+len(M_),np.float32);p=0
    while p<L+start:
        g=np.ones(len(M_),np.float32)
        if p:g[:XF]=np.linspace(0,1,XF)
        g[-XF:]=np.linspace(1,0,XF);b[p:p+len(M_)]+=M_*g;p+=len(M_)-XF
    l=np.full(L,10**(db/20),np.float32)
    for a,e in holds:l[int(a*SR):int(e*SR)]=10**((db+3)/20)
    return b[start:start+L]*vr*ma(l,SR//3)*ma(1-.55*np.clip(ma(np.abs(vo),2400)/REF,0,1),SR)
def sb(s):P=np.abs(np.fft.rfft(s))**2;f=np.fft.rfftfreq(len(s),1/SR);q=np.cumsum(P)/P.sum();lo=max(200,f[np.searchsorted(q,.2)]);return lo,max(lo*3,min(9000,f[np.searchsorted(q,.8)]))
def bm(x,lo,hi):Y=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);Y[(f<lo)|(f>hi)]=0;return np.fft.irfft(Y,len(x))
EV=[]
for e in EX:
    r=next(r for r in e[5] if r[0]=='BIG');n=len(e[4].replace('’',"'").split());EV.append(('b',cue(WM,r[1],e[4].replace('’',"'"),end=True)+.02,'reveal'))
for q in QZ:EV.append(('b',cue(WM,q[3],end=True)+.02,'answer'))
for it in D['main']['items']:
    if it['k']=='hold':EV.append(('c',it['o']/30,'count'))
    if it['k']=='travel':EV.append(('w',it['o']/30-.05,'travel'))
def sfx(base):
    out=np.zeros_like(base);cs=np.concatenate([[0],np.cumsum(v.astype(np.float64)**2)]);rep=[]
    for kd,t,nm in EV:
        s,tg,flr=dict(b=(BELL,4.5,-17 if nm=='reveal' else -15),w=(SEC,4,-16),c=(CLK,3,-15))[kd];i=int(t*SR)
        if kd=='b':
            js=np.arange(i,i+int(.6*SR),480);q=np.where((cs[js+7200]-cs[js])/7200<(.14*vr)**2)[0];i=int(js[q[0]] if len(q) else js[np.argmin(cs[js+7200]-cs[js])])
        w=min(int(.35*SR),len(s));lo,hi=sb(s[:w]);rb=np.sqrt((bm(base[i:i+w],lo,hi)**2).mean())+1e-9;rx=np.sqrt((bm(s[:w],lo,hi)**2).mean())+1e-9
        g=max(rb*np.sqrt(10**(tg/10)-1)/rx,vp*10**(flr/20));g=min(g,(.17 if nm=='reveal' else .25)*vp);n=min(len(s),len(out)-i);out[i:i+n]+=s[:n]*g;rep.append(f'{nm}@{i/SR:.1f} {20*np.log10(g/vp):.0f}dB')
    return out,rep
def save(x,f):
    y=(np.clip(x,-1,1)*32767).astype(np.int16);w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(y.tobytes());w.close()
    j=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','aformat=channel_layouts=stereo,ebur128','-f','null','-'],capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',j)[-1])
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',f'aformat=channel_layouts=stereo,volume={-14-I}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000','-ar','48000',f.replace('.wav','_n.wav')],check=True);return I
HOL=[(i['o']/30,(i['o']+i['n'])/30) for i in D['main']['items'] if i['k'] in('hold','travel')]
BM=bed(v,20*SR,HOL);SF,REP=sfx(v+BM)
if __name__=='__main__':
    np.save('a/vs.npy',v+SF);np.save('a/v.npy',v);np.save('a/hook.npy',VO['hook'])
    def fd(b,i,o):b=b.copy();b[:int(i*SR)]*=np.linspace(0,1,int(i*SR));b[-int(o*SR):]*=np.linspace(1,0,int(o*SR));return b
    hk=VO['hook']+fd(bed(VO['hook']),.5,.4);mn=v+SF+fd(BM,1,3)
    print(save(np.concatenate([hk,mn]),'a/yt.wav'),len(hk)/SR,len(mn)/SR);print(vr,vp);print(REP)
