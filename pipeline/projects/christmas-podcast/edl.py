import json,numpy as np,wave
R='/tmp/claude-0/s/749570254930/scratchpad/v13/';SR=48000;FPS=30
w=wave.open(R+'w/a48.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
D=len(x)/SR
hop=480;n=len(x)//hop;e=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1));db=20*np.log10(e+1e-9);fl=np.percentile(db,10)
CUTS=[(5.30,5.80),(42.22,42.78),(45.18,47.36),(51.45,53.40),(54.98,57.70),(101.10,102.07),(108.50,109.02),(136.70,137.60),(204.22,206.72),(209.55,211.40),(217.42,218.40),(219.64,221.20),(224.70,227.24)]
def refine(t,r=0.04):
    i0=int((t-r)*100);i1=int((t+r)*100);j=i0+int(np.argmin(e[i0:i1]));return j/100+0.005
END=242.4
keep=[];a=0.0
for c0,c1 in CUTS:
    keep.append((a,refine(c0)));a=refine(c1)
keep.append((a,END))
# silence compression inside keeps
sil=db<fl+12
out=[]
for a,b in keep:
    i=int(a*100);j=int(b*100);s=a;k=i
    while k<j:
        if sil[k]:
            m=k
            while m<j and sil[m]: m+=1
            L=(m-k)/100
            if L>0.48 and k>i and m<j:
                out.append((s,k/100+0.16));s=m/100-0.16
            k=m
        else: k+=1
    out.append((s,b))
# frame-align
segs=[];t=0
for a,b in out:
    nfr=round((b-a)*FPS)
    if nfr<2: continue
    segs.append(dict(a=a,b=a+nfr/FPS,o=t,n=nfr));t+=nfr/FPS
NF=sum(s['n'] for s in segs)
parts=[]
for s in segs:
    seg=x[int(s['a']*SR):int(s['a']*SR)+s['n']*1600].copy();f=int(.008*SR);seg[:f]*=np.linspace(0,1,f);seg[-f:]*=np.linspace(1,0,f);parts.append(seg)
v=np.concatenate(parts);y=(np.clip(v,-1,1)*32767).astype(np.int16)
o=wave.open(R+'p/voice_raw.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
def M(t):
    for s in segs:
        if s['a']-1e-6<=t<=s['b']+1e-6: return s['o']+t-s['a']
    return None
# captions from first-pass words, fixed spellings
FIX={'Philips':'Phillips','favorite':'favourite','Farrell':'Ferrell','cliche':'cliché','gonna':'going to'}
W=[q for s in json.load(open(R+'w/tr.json')) for q in s['words']]
words=[]
for q in W:
    mid=(q['s']+q['e'])/2;ws=q['w'].strip()
    for k,v2 in FIX.items(): ws=ws.replace(k,v2)
    best=None
    for sg in segs:
        ov=min(q['e'],sg['b'])-max(q['s'],sg['a'])
        if ov>0.04 and (best is None or ov>best[0]): best=(ov,sg)
    if best is None: continue
    sg=best[1];m=sg['o']+max(q['s'],sg['a'])-sg['a'];me=sg['o']+min(q['e'],sg['b'])-sg['a']
    words.append(dict(w=ws,s=m,e=max(me,m+0.08),src=q['s']))
json.dump(dict(segs=segs,NF=NF,words=words,dur=D),open(R+'p/edl.json','w'))
print(NF,NF/FPS,len(segs),'cut',D-NF/FPS)
print(' '.join(q['w'] for q in words))
