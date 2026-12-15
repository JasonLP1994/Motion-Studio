import json,subprocess,numpy as np,wave,os
D=json.loads(open('g/data.js').read()[12:].rstrip().rstrip(';'));C=D['C'];N=D['N'];SC=D['SC'];H=[D['HOLD']];HL=150;SR=48000
json.dump(dict(H=H,HL=HL),open('final_map.json','w'))
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True);return np.frombuffer(r.stdout,np.float32).copy()
v=load('voice.wav')[:N*1600];parts=[];prev=0
for h in H: parts+=[v[prev*1600:h*1600],np.zeros(HL*1600,np.float32)];prev=h
parts.append(v[prev*1600:]);v=np.concatenate(parts);L=len(v)
def mp(t): return t+sum(HL/30 for h in H if h/30<=t+1e-6)
env=np.convolve(np.abs(v),np.ones(2400)/2400,'same');vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean())
w=2400;vp=np.percentile(np.abs(v[:len(v)//w*w].reshape(-1,w)).max(1),95)
bed=np.zeros(L,np.float32);XF=int(1.5*SR)
secs=[(0,mp(SC[2]),'/tmp/claude-0/s/749570254930/scratchpad/mus/m723.mp3',0),(mp(SC[2]),mp(SC[3]),'/tmp/claude-0/s/749570254930/scratchpad/mus/m140.mp3',5),(mp(SC[3]),L/SR,'/tmp/claude-0/s/749570254930/scratchpad/mus/m723.mp3',20)]
for a,b,f,off in secs:
    m=load(f);ref=np.sqrt((m[SR*5:SR*60]**2).mean());m=np.tile(m,6)/ref
    i0=max(0,int(a*SR)-XF//2);i1=min(L,int(b*SR)+XF//2);n=i1-i0;seg=m[int(off*SR):int(off*SR)+n]
    g=np.ones(n,np.float32)
    if i0>0: g[:XF]=np.linspace(0,1,XF)
    if i1<L: g[-XF:]=np.linspace(1,0,XF)
    bed[i0:i1]+=seg*g
duck=1-0.45*np.clip(env/(np.percentile(env,90)+1e-9),0,1);duck=np.convolve(duck,np.ones(SR)/SR,'same')
bed=bed*vr*10**(-21/20)*duck;bed[:SR]*=np.linspace(0,1,SR);bed[-3*SR:]*=np.linspace(1,0,3*SR)
out=v+bed
def add(f,t,rel,maxlen=None,fade=0.15):
    s=load(f)
    if maxlen: s=s[:int(maxlen*SR)].copy();fl=int(fade*SR);s[-fl:]*=np.linspace(1,0,fl)
    s=s/(np.abs(s).max()+1e-9)*vp*10**(rel/20);i=int(t*SR);n=min(len(s),L-i)
    if i>=0 and n>0: out[i:i+n]+=s[:n]
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx'
for s in SC+[C['d0']]: add(X+'/impact/fs-222517-dramatic-hit.ogg',mp(s),-12)
for k in ['wid','wid2','wid3','t1c','noext','d1c','down','valid','rall','score']: add(X+'/impact/kenney-impact-impactsoft-heavy-001.ogg',mp(C[k]),-15)
add(X+'/impact/fs-177242-cinematic-impact.ogg',mp(C['closed'])+2.6,-8)
for k,dt in [('t1',0),('t1b',.3),('trule',0),('e1',0),('e3',0),('tsent',.6),('d1',0),('dvd',0),('vmean',0),('f1',0),('f3',0),('dsent',.6),('iadds',0),('irule',0),('g1',0),('g4',0),('isent',.5),('sp',0),('like',0),('live',0),('same',0),('r1',0),('r2',0),('r3',0),('read',0)]:
    add(X+'/typing/fs-323432-typing.ogg',mp(C[k]+dt),-24,maxlen=0.9)
for s in SC+[C['d0']]: add(X+'/typing/fs-323432-typing.ogg',mp(s)+0.2,-22,maxlen=0.7)
tk=sorted(os.listdir(X+'/tick'))
for h in H:
    t0=mp(h/30)-HL/30
    for j in range(5): add(X+'/tick/'+tk[j%len(tk)],t0+j+0.02,-10)
for i in range(1,7): add(X+'/impact/kenney-impact-impactsoft-heavy-000.ogg',mp(C['a%d'%i]+(0.6 if i>=5 else 0.7)),-17)
y=(np.clip(out,-1,1)*32767).astype(np.int16);o=wave.open('mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
nv=(np.clip(out-v,-1,1)*32767).astype(np.int16);o=wave.open('nonvoice.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(nv.tobytes());o.close()
print(L/SR)
