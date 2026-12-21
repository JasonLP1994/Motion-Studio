import json,subprocess,numpy as np,wave
src=open('/tmp/claude-0/s/749570254930/scratchpad/v14/p/gfx.py').read().split("if __name__=='__main__':")[0];g={};exec(src,g)
R='/tmp/claude-0/s/749570254930/scratchpad/v14/';SR=48000
def ma(x,k):
    c=np.cumsum(np.concatenate([[0],x]).astype(np.float64));h=k//2;i=np.arange(len(x));a=np.clip(i-h,0,len(x));b=np.clip(i+k-h,0,len(x));return ((c[b]-c[a])/np.maximum(b-a,1)).astype(np.float32)
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
NF=g['NF'];L=NF*1600;v=load(R+'p/voice.wav');v=np.pad(v,(0,max(0,L-len(v))))[:L]
env=ma(np.abs(v),2400);vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean());vp=np.percentile(np.abs(v[:L//2400*2400].reshape(-1,2400)).max(1),95)
m=load(R+'../mus/m584.mp3');m=m/np.sqrt((m[SR*10:SR*120]**2).mean())
XF=SR*6;seg=m[SR*1:len(m)-SR*3];bed=np.zeros(L+len(seg),np.float32);p=0;step=len(seg)-XF
while p<L:
    gg=np.ones(len(seg),np.float32);gg[:XF]=np.linspace(0,1,XF) if p else 1;gg[-XF:]=np.linspace(1,0,XF);bed[p:p+len(seg)]+=seg*gg;p+=step
bed=bed[:L];duck=ma(1-0.55*np.clip(env/(np.percentile(env,90)+1e-9),0,1),SR)
lvl=np.full(L,10**(-24/20),np.float32)
for h,n in zip(g['HOLDS'],g['HN']): lvl[int(h*SR):int((h+n)*SR)]=10**(-21/20)
lvl=ma(lvl,SR//3);bed=bed*vr*lvl*duck;bed[:SR]*=np.linspace(0,1,SR);bed[-4*SR:]*=np.linspace(1,0,4*SR)
out=v+bed
# ---- designed sounds (warm, acoustic-like)
rng=np.random.default_rng(1)
def tick(strong=False):
    n=int(0.09*SR);t=np.arange(n)/SR;noise=rng.standard_normal(n)*np.exp(-t*180)
    # wooden body resonances
    body=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in [(1150,1.0,70),(1950,0.5,90),(520,0.6,55)])
    x=0.35*noise+body
    # soften highs: one-pole low-pass
    y=np.zeros_like(x);c=0.35
    for i in range(1,n): y[i]=y[i-1]+c*(x[i]-y[i-1])
    if strong: y*=1.3
    return y/np.abs(y).max()
def bell(f0=880,dur=1.6):
    n=int(dur*SR);t=np.arange(n)/SR
    x=sum(a*np.sin(2*np.pi*f0*r*t+0.3*r)*np.exp(-t*d) for r,a,d in [(1,1.0,2.6),(2.0,0.45,4.0),(3.01,0.22,6.5),(4.2,0.10,9)])
    x*=np.minimum(1,t/0.004);return x/np.abs(x).max()
def put(s,t,rel):
    i=int(t*SR)
    if 0<=i<L: n=min(len(s),L-i);out[i:i+n]+=s[:n]*vp*10**(rel/20)
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx/'
def ld(f,maxs=None,fade=0.25):
    w=load(X+f);w=w/np.abs(w).max()
    if maxs: w=w[:int(maxs*SR)];k=int(fade*SR);w[-k:]*=np.linspace(1,0,k)
    return w
BELL=ld('ding/fs-571513-soft-notifications-bell-ding-d.ogg');AIR=ld('whoosh/fs-169867-swoosh.ogg',0.9,0.35);SEC=ld('transition/fs-816262-broomstick-whoosh-3-quiet-okm1.ogg')
TK=tick()
# 1) countdown: one soft tick per second
for h,n in zip(g['HOLDS'],g['HN']):
    for j in range(int(round(n))): put(TK,h+0.08+j,-26)
# 2) quiz answer: soft real bell, noticeable
for tq,ta in g['QT']: put(BELL,ta+0.02,-16)
# 3) each new word appears: air swoosh into the bell
for k,(tn,tw,te,tend) in enumerate(g['EV']):
    put(AIR,tw-0.45,-21);put(BELL,tw+0.02,-19)
# 4) new sections + background change: soft low whoosh
ST=g['ST']
for sct in [ST['2'],ST['3'],ST['4']]+([g['TSW']] if g['TSW'] else []): put(SEC,sct-0.35,-20)
y=(np.clip(out,-1,1)*32767).astype(np.int16);o=wave.open(R+'p2/mix6.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
# demo clip of the new sounds for checking
d=np.zeros(10)
y=(np.clip(d,-1,1)*32767).astype(np.int16);o=wave.open(R+'p2/sfx_demo6.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
print('ok')
