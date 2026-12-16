import json,numpy as np,wave
R='/tmp/claude-0/s/749570254930/scratchpad/v12/'
SR=48000;FPS=30
def wav(k):
    w=wave.open(R+f'w/{k}.48.wav');return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
A={'vo1':wav('vo1_131513'),'vo2':wav('vo2_131555')}
W={}
for k,f in [('vo1','vo1_131513'),('vo2','vo2_131555')]:
    W[k]=[w for s in json.load(open(R+f'w/{f}.tr.json')) for w in s['words']]
# phrases (src, first word start, last word end, tail pad)
PH=[('vo1',0.00,2.42,.22),('vo1',3.04,7.32,.22),('vo1',7.98,10.46,.25),
    ('vo2',0.00,3.04,.22),('vo2',3.68,6.26,.25),('vo2',7.06,10.12,.22),('vo2',10.60,12.34,.25),
    ('vo2',12.96,14.70,.25),('vo2',15.14,18.60,.30),('vo2',19.12,21.28,.30),('vo2',21.84,23.24,.22),
    ('vo2',23.92,24.26,.32),('vo2',25.32,25.56,.32),('vo2',26.38,26.72,.32),('vo2',27.46,29.00,.35),
    ('vo2',29.78,32.80,.25),('vo2',33.38,36.88,.9)]
def env(x):
    return np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))
iv=[]
for k,(src,s,e,tp) in enumerate(PH):
    pe=PH[k-1][2] if k and PH[k-1][0]==src else 0
    ns=PH[k+1][1] if k+1<len(PH) and PH[k+1][0]==src else 1e9
    x=A[src];E=env(x);thr=max(np.percentile(E,30)*3,0.006)
    i0=int(max(pe+0.05,s-0.3)*SR);i1=int((s+0.6)*SR)
    on=np.argmax(E[i0:i1]>0.03)+i0;a=max(pe+0.04,on/SR-0.10,0,(iv[-1][2] if iv and iv[-1][0]==src else 0))
    # end: last sample above thr within [e-0.3,e+0.4]
    j0=int((e-0.3)*SR);j1=min(len(x),int(min(e+0.4,ns-0.1)*SR));idx=np.where(E[j0:j1]>0.012)[0]
    off=(j0+idx[-1])/SR if len(idx) else e
    b=min(len(x)/SR,off+tp*0.6,ns-0.06)
    if (src,s)==('vo2',7.06): a=7.0
    iv.append([src,a,b])
# frame-align output durations
out=[];t=0;parts=[]
for src,a,b in iv:
    n=round((b-a)*FPS);b=a+n/FPS
    out.append(dict(src=src,a=a,b=b,o=t,n=n));t+=n/FPS
    seg=A[src][int(a*SR):int(a*SR)+n*1600].copy()
    f=int(.008*SR);seg[:f]*=np.linspace(0,1,f);seg[-f:]*=np.linspace(1,0,f);parts.append(seg)
v=np.concatenate(parts);NF=sum(o['n'] for o in out)
def M(src,tt):
    for o in out:
        if o['src']==src and o['a']-0.02<=tt<=o['b']+0.02: return o['o']+tt-o['a']
    # nearest
    c=[o for o in out if o['src']==src];o=min(c,key=lambda o:min(abs(tt-o['a']),abs(tt-o['b'])))
    return o['o']+min(max(tt,o['a']),o['b'])-o['a']
words=[]
for src in ['vo1','vo2']:
    for w in W[src]:
        if any(o['src']==src and o['a']-0.5<=w['s']<=o['b']-0.05 for o in out):
            words.append(dict(w=w['w'].strip().replace('practice','practise'),s=M(src,w['s']),e=M(src,w['e'])))
words.sort(key=lambda w:w['s'])
y=(np.clip(v,-1,1)*32767).astype(np.int16);o=wave.open(R+'p/voice_raw.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
json.dump(dict(iv=out,words=words,NF=NF),open(R+'p/edl.json','w'),indent=0)
print(NF,NF/FPS);[print(f"{o['src']} {o['a']:.2f}-{o['b']:.2f} -> {o['o']:.2f}") for o in out]
print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in words))
