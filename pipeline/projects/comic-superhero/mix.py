import re,json,subprocess,numpy as np,wave
D=json.loads(re.sub(r'^window.DATA=|;\s*$','',open('g/data.js').read()));C=D['C'];N=D['N']
H=[round(h*30) for h in json.load(open('holds.json'))];HL=90
SR=48000;FPS=30
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True);return np.frombuffer(r.stdout,np.float32).copy()
v=load('voice.wav')[:N*1600]
# insert holds into voice
parts=[];prev=0
for h in H: parts+= [v[prev*1600:h*1600],np.zeros(HL*1600,np.float32)];prev=h
parts.append(v[prev*1600:]);v=np.concatenate(parts);L=len(v);NF=L//1600
def mp(t): return t+sum(HL/FPS for h in H if h/FPS<=t+1e-6)
env=np.convolve(np.abs(v),np.ones(2400)/2400,'same');vr=np.sqrt((v[env>np.percentile(env,50)]**2).mean())
w=2400;vp=np.percentile(np.abs(v[:len(v)//w*w].reshape(-1,w)).max(1),95)
# music sections (final times)
SC=D['SC'];sec=[(0,mp(SC[1]),'/tmp/claude-0/s/749570254930/scratchpad/mus/m34.mp3',0),(mp(SC[1]),mp(SC[2]),'/tmp/claude-0/s/749570254930/scratchpad/mus/m140.mp3',2),(mp(SC[2]),mp(SC[3]),'/tmp/claude-0/s/749570254930/scratchpad/mus/m31.mp3',8.5),(mp(SC[3]),mp(C['score_e'])+0.8,'/tmp/claude-0/s/749570254930/scratchpad/mus/m723.mp3',4),(mp(C['score_e'])+0.8,L/SR,'/tmp/claude-0/s/749570254930/scratchpad/mus/m34.mp3',30)]
bed=np.zeros(L,np.float32);XF=int(1.2*SR)
for a,b,f,off in sec:
    m=load(f);ref=np.sqrt((m[SR*5:SR*60]**2).mean());m=m/ref
    i0=max(0,int(a*SR)-XF//2);i1=min(L,int(b*SR)+XF//2);n=i1-i0
    seg=m[int(off*SR):int(off*SR)+n]
    if len(seg)<n: seg=np.concatenate([seg,np.zeros(n-len(seg),np.float32)])
    g=np.ones(n,np.float32);g[:XF]=np.linspace(0,1,XF) if i0>0 else 1;g[-XF:]=np.linspace(1,0,XF)
    bed[i0:i1]+=seg*g
duck=1-0.45*np.clip(env/(np.percentile(env,90)+1e-9),0,1);duck=np.convolve(duck,np.ones(SR)/SR,'same')
bed=bed*vr*10**(-19/20)*duck
bed[:SR]*=np.linspace(0,1,SR);bed[-3*SR:]*=np.linspace(1,0,3*SR)
out=v+bed
def add(f,t,rel):
    s=load(f);s=s/(np.abs(s).max()+1e-9)*vp*10**(rel/20);i=int(t*SR)
    if i<0:return
    n=min(len(s),L-i)
    if n>0: out[i:i+n]+=s[:n]
X='/home/user/motion-studio/.claude/skills/sound-effects/sfx'
wh=[X+'/transition/fs-683096-woosh.ogg',X+'/transition/fs-786514-swoosh-v2.ogg']
imp=[X+'/impact/kenney-impact-impactpunch-heavy-000.ogg',X+'/impact/kenney-impact-impactpunch-heavy-001.ogg']
pops=[X+'/pop/fs-824189-pop-in-sfx.ogg',X+'/pop/fs-447910-plop.ogg',X+'/pop/fs-258269-mouth-pop.ogg']
for i,s in enumerate(SC): add(wh[i%2],mp(s)-0.35,-12); add(imp[i%2],mp(s)-0.02,-10)
for i in range(1,11): add(imp[i%2],mp(C[f'i{i}'])+0.0,-14); add(pops[i%3],mp(C[f'i{i}'])+0.12,-16)
for i,k in enumerate(['ten','three','villains','plan','covered','q1','q2','q3','score','und','fav','likeme','inbox','pw','greek','i9p','name','remember0']):
    if k in C: add(pops[i%3],mp(C[k])+0.05,-18)
tk=[X+'/tick/'+f for f in sorted(__import__('os').listdir(X+'/tick'))]
for h in H:
    t0=mp(h/FPS)-HL/FPS
    for j in range(3): add(tk[j%len(tk)],t0+j+0.02,-9)
for k in ['q1a','q2a','q3a']: add(X+'/ding/kenney-interface-confirmation-001.ogg',mp(C[k])+0.05,-10)
nv=out-v
yy=(np.clip(nv,-1,1)*32767).astype(np.int16)
o=wave.open('nonvoice.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(yy.tobytes());o.close()
y=(np.clip(out,-1,1)*32767).astype(np.int16)
o=wave.open('mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
json.dump(dict(H=H,HL=HL,NF=NF),open('final_map.json','w'))
print(L/SR,NF)
