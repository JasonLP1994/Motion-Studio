import json,subprocess,numpy as np,wave,sys
sys.argv=['x'];import gfx
R='/tmp/claude-0/s/749570254930/scratchpad/v12/';SR=48000
def load(f,ss=None,t=None):
    a=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+(['-t',str(t)] if t else [])+['-i',f,'-ac','1','-ar','48000','-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True,check=True).stdout,np.float32).copy()
v=load(R+'p/voice.wav');NF=gfx.NF;L=NF*1600;v=np.pad(v,(0,max(0,L-len(v))))[:L]
env=np.convolve(np.abs(v),np.ones(2400)/2400,'same');vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean())
w=2400;vp=np.percentile(np.abs(v[:len(v)//w*w].reshape(-1,w)).max(1),95)
# natural sound from footage shots
sh=json.load(open(R+'p/shots.json'));S=sh['S'];fr=sh['fr']
nat=np.zeros(L,np.float32)
for i,s in enumerate(S):
    if s[1]!='f': continue
    f0,f1=fr[i],fr[i+1];cl=[k for k in gfx.__dict__.get('C',{})] 
    src=R+'dl/'+[x for x in __import__('os').listdir(R+'dl') if x.startswith(s[2])][0]
    a=load(src,s[3],(f1-f0)/30+0.1)[: (f1-f0)*1600];n=len(a);g=np.ones(n,np.float32);k=min(1200,n//4);g[:k]=np.linspace(0,1,k);g[-k:]=np.linspace(1,0,k)
    nat[f0*1600:f0*1600+n]+=a*g
nr=np.sqrt((nat**2).mean())+1e-9
duckn=1-0.6*np.clip(env/(np.percentile(env,90)+1e-9),0,1);duckn=np.convolve(duckn,np.ones(SR//4)/(SR//4),'same')
nat=nat/nr*vr*10**(-20/20)*duckn
# music
m=load(R+'../mus/m135.mp3');ref=np.sqrt((m[SR*5:SR*60]**2).mean());m=m[int(2*SR):int(2*SR)+L]/ref
m=np.pad(m,(0,max(0,L-len(m))))
duck=1-0.4*np.clip(env/(np.percentile(env,90)+1e-9),0,1);duck=np.convolve(duck,np.ones(SR)/SR,'same')
m=np.concatenate([np.zeros(int(2.5*SR),np.float32),m])[:L];bed=m*vr*10**(-18/20)*duck;i0=int(2.5*SR);bed[i0:i0+SR//3]*=np.linspace(0,1,SR//3);bed[-int(2.5*SR):]*=np.linspace(1,0.0,int(2.5*SR))
out=v+nat+bed
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx/'
def add(f,t,rel):
    s=load(X+f);s=s/(np.abs(s).max()+1e-9)*vp*10**(rel/20);i=int(t*SR)
    if i<0 or i>=L: return
    n=min(len(s),L-i);out[i:i+n]+=s[:n]
for e in gfx.EL:
    k=e['kind'];t=e['t0']
    if k=='pop': add('pop/kenney-interface-drop-002.ogg',t+0.02,-19)
    elif k=='rise': add('pop/kenney-interface-pluck-001.ogg',t+0.03,-24)
    elif k=='stick': add('pop/fs-447910-plop.ogg',t+0.05,-21)
    elif k=='stamp': add('ding/fs-571513-soft-notifications-bell-ding-d.ogg',t+0.05,-18)
    elif k in('slide','drop'): add('whoosh/fs-683101-quick-woosh.ogg',t-0.05,-24)
for i,t in enumerate(gfx.TV): add('pop/kenney-interface-pluck-002.ogg',t-0.08,-20)
y=(np.clip(out,-1,1)*32767).astype(np.int16);o=wave.open(R+'p/mixy.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
print(L/SR)
