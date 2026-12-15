import json,subprocess,numpy as np,wave,os
D=json.loads(open('g/data.js').read()[12:].rstrip().rstrip(';'));C=D['C'];N=D['N'];SC=D['SC']
FM=json.load(open('final_map.json'));H=FM['H'];HL=FM['HL'];SR=48000
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True);return np.frombuffer(r.stdout,np.float32).copy()
v=load('voice.wav')[:N*1600];parts=[];prev=0
for h in H: parts+=[v[prev*1600:h*1600],np.zeros(HL*1600,np.float32)];prev=h
parts.append(v[prev*1600:]);v=np.concatenate(parts);L=len(v)
def mp(t): return t+sum(HL/30 for h in H if h/30<=t+1e-6)
env=np.convolve(np.abs(v),np.ones(2400)/2400,'same');vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean())
w=2400;vp=np.percentile(np.abs(v[:len(v)//w*w].reshape(-1,w)).max(1),95)
m=load('/tmp/claude-0/s/749570254930/scratchpad/mus/m634.mp3');ref=np.sqrt((m[SR*5:SR*60]**2).mean());m=np.tile(m,3)[SR*2:SR*2+L]/ref
duck=1-0.45*np.clip(env/(np.percentile(env,90)+1e-9),0,1);duck=np.convolve(duck,np.ones(SR)/SR,'same')
bed=m*vr*10**(-21/20)*duck;bed[:SR]*=np.linspace(0,1,SR);bed[-3*SR:]*=np.linspace(1,0,3*SR)
out=v+bed
def add(f,t,rel):
    s=load(f);s=s/(np.abs(s).max()+1e-9)*vp*10**(rel/20);i=int(t*SR);n=min(len(s),L-i)
    if i>=0 and n>0: out[i:i+n]+=s[:n]
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx'
pops=[X+'/pop/fs-824189-pop-in-sfx.ogg',X+'/pop/fs-447910-plop.ogg',X+'/pop/fs-467951-ui-button-click.ogg']
for i,s in enumerate(SC): add(X+'/transition/fs-683096-woosh.ogg',mp(s)-0.35,-13); add(X+'/impact/kenney-impact-impactsoft-heavy-000.ogg',mp(s),-14)
keys=['h1','h2','h3','coll','def','nat','hund','overuse','d1','d2','d3','m1','m2','m3','dtask','mres','phr','dc','cc','tp','aq','gs','study','grad','degree','q0','score','w1b','w2b','art','sub']
for i,k in enumerate(keys): add(pops[i%3],mp(C[k])+0.05,-19)
for k in ['h1','h2','h3']: add(X+'/pop/fs-467951-ui-button-click.ogg',mp(C[k])+0.55,-15)
tk=sorted(os.listdir(X+'/tick'))
for h in H:
    t0=mp(h/30)-HL/30
    for j in range(5): add(X+'/tick/'+tk[j%len(tk)],t0+j+0.02,-10)
for k in ['a1','a2','a3','a4','a5']: add(X+'/ding/kenney-interface-confirmation-001.ogg',mp(C[k])+0.05,-16)
y=(np.clip(out,-1,1)*32767).astype(np.int16);o=wave.open('mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
nv=((np.clip(out-v,-1,1))*32767).astype(np.int16);o=wave.open('nonvoice.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(nv.tobytes());o.close()
print(L/SR)
