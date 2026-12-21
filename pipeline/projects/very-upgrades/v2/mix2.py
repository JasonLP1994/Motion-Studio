import json,subprocess,numpy as np,wave,sys,os
src=open('/tmp/claude-0/s/749570254930/scratchpad/v14/p/gfx.py').read().split("if __name__=='__main__':")[0]
g={};exec(src,g)
R='/tmp/claude-0/s/749570254930/scratchpad/v14/';SR=48000
def ma(x,k):
    c=np.cumsum(np.concatenate([[0],x]).astype(np.float64));h=k//2
    i=np.arange(len(x));a=np.clip(i-h,0,len(x));b=np.clip(i+k-h,0,len(x));return ((c[b]-c[a])/np.maximum(b-a,1)).astype(np.float32)
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
NF=g['NF'];L=NF*1600;v=load(R+'p/voice.wav');v=np.pad(v,(0,max(0,L-len(v))))[:L]
env=ma(np.abs(v),2400);vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean())
vp=np.percentile(np.abs(v[:L//2400*2400].reshape(-1,2400)).max(1),95)
m=load(R+'../mus/m634.mp3');ref=np.sqrt((m[SR*10:SR*90]**2).mean());m=m/ref
XF=SR*3;seg=m[SR*2:len(m)-SR*2];bed=np.zeros(L+len(seg),np.float32);p=0;step=len(seg)-XF
while p<L:
    gg=np.ones(len(seg),np.float32);gg[:XF]=np.linspace(0,1,XF) if p else 1;gg[-XF:]=np.linspace(1,0,XF);bed[p:p+len(seg)]+=seg*gg;p+=step
bed=bed[:L]
duck=1-0.5*np.clip(env/(np.percentile(env,90)+1e-9),0,1);duck=ma(duck,SR)
lvl=np.full(L,10**(-24/20),np.float32)
for h,n in zip(g['HOLDS'],g['HN']): lvl[int(h*SR):int((h+n)*SR)]=10**(-20/20)
lvl=ma(lvl,SR//3)
bed=bed*vr*lvl*duck;bed[:SR]*=np.linspace(0,1,SR);bed[-4*SR:]*=np.linspace(1,0,4*SR)
out=v+bed
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx/'
def add(f,t,rel):
    s=load(X+f);s=s/(np.abs(s).max()+1e-9)*vp*10**(rel/20);i=int(t*SR)
    if 0<=i<L: n=min(len(s),L-i);out[i:i+n]+=s[:n]
tk=sorted(os.listdir(X+'tick'))
for k,(tn,tw,te,tend) in enumerate(g['EV']):
    add('click/kenney-interface-select-001.ogg',tn,-24)
    add('whoosh/fs-683101-quick-woosh.ogg',tw-0.15,-25)
    add('ding/kenney-interface-confirmation-001.ogg',tw+0.8,-21)
for k,(tt,a,b) in g['NOTES'].items(): add('pop/fs-447910-plop.ogg',tt,-23)
for h,n in zip(g['HOLDS'],g['HN']):
    for j in range(int(round(n))): add('tick/'+tk[j%len(tk)],h+j+0.02,-14)
for tq,ta in g['QT']: add('ding/kenney-interface-confirmation-003.ogg',ta+0.05,-19)
if g['TSW']: add('whoosh/fs-169867-swoosh.ogg',g['TSW']-0.3,-20)
PL=json.load(open(R+'p2/plan.json'))
for b in PL['brolls']: add('whoosh/fs-683101-quick-woosh.ogg',b['a']-0.12,-29)
y=(np.clip(out,-1,1)*32767).astype(np.int16);o=wave.open(R+'p2/mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
print(L/SR)
