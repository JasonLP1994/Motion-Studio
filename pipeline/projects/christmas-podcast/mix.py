import json,subprocess,numpy as np,wave,sys
sys.argv=['x'];import gfx
R='/tmp/claude-0/s/749570254930/scratchpad/v13/';SR=48000
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
v=load(R+'p/voice.wav');L=gfx.NF*1600;v=np.pad(v,(0,max(0,L-len(v))))[:L]
env=np.convolve(np.abs(v),np.ones(2400)/2400,'same');vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean())
vp=np.percentile(np.abs(v[:L//2400*2400].reshape(-1,2400)).max(1),95)
m=load(R+'../mus/m897.mp3');ref=np.sqrt((m[SR*5:SR*60]**2).mean());m=m/ref
XF=SR*3;seg=m[:len(m)-SR];bed=np.zeros(L+len(seg),np.float32);p=0;step=len(seg)-XF
while p<L:
    g=np.ones(len(seg),np.float32);g[:XF]=np.linspace(0,1,XF) if p else 1;g[-XF:]=np.linspace(1,0,XF);bed[p:p+len(seg)]+=seg*g;p+=step
bed=bed[:L]
duck=1-0.5*np.clip(env/(np.percentile(env,90)+1e-9),0,1);duck=np.convolve(duck,np.ones(SR)/SR,'same')
lvl=np.full(L,10**(-23/20),np.float32)
for s0,s1 in gfx.SNOW: # sections a touch louder
    i0=int(s0*SR);i1=int(min(s1,s0+4)*SR);lvl[i0:i1]=10**(-19/20)
lvl=np.convolve(lvl,np.ones(SR//2)/(SR//2),'same')
bed=bed*vr*lvl*duck;bed[:SR]*=np.linspace(0,1,SR);bed[-4*SR:]*=np.linspace(1,0,4*SR)
out=v+bed
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx/'
def add(f,t,rel):
    s=load(X+f);s=s/(np.abs(s).max()+1e-9)*vp*10**(rel/20);i=int(t*SR)
    if 0<=i<L: n=min(len(s),L-i);out[i:i+n]+=s[:n]
for e in gfx.EL:
    k=e['kind'];t=e['t0']
    if k=='ticket': add('pop/kenney-interface-pluck-001.ogg',t+0.05,-24)
    elif k=='marq': add('whoosh/fs-683101-quick-woosh.ogg',t-0.1,-26);add('ding/fs-349504-triangle-open-04.ogg',t+0.1,-22)
    elif k=='pop': add('pop/kenney-interface-drop-002.ogg',t+0.02,-24)
    elif k=='stick': add('pop/fs-447910-plop.ogg',t+0.05,-24)
nm=sys.argv[1] if len(sys.argv)>1 else 'mix'
y=(np.clip(out,-1,1)*32767).astype(np.int16);o=wave.open(R+'p/mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
np.save(R+'p/bed.npy',bed)
print(L/SR)
