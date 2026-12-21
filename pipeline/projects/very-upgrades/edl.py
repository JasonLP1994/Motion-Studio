import json,numpy as np,wave,re
R='/tmp/claude-0/s/749570254930/scratchpad/v14/';SR=48000;FPS=30
X={};E={}
for n in (1,2,3,4):
    w=wave.open(R+f'w/r{n}.48.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;X[n]=x
    hop=480;e=np.sqrt((x[:len(x)//hop*hop].reshape(-1,hop)**2).mean(1));E[n]=20*np.log10(e+1e-9)
KEEP={1:(4.80,60.95),2:(4.85,167.25),3:(4.80,168.95),4:(4.30,223.75)}
CUTS={2:[(53.00,53.44),(56.80,65.42)],3:[(34.66,42.32),(59.50,67.96),(74.20,74.60),(136.44,136.68)],4:[(75.62,78.30),(189.62,191.70)]}
ANS=[27.78,40.84,49.58,61.18,69.9,91.56,101.78,109.88,118.94,129.12]
HOLD=3.0
def refine(n,t,r=0.05):
    i0=int((t-r)*100);i1=int((t+r)*100);return (i0+int(np.argmin(E[n][i0:i1])))/100+0.005
items=[]
for n in (1,2,3,4):
    a,b=KEEP[n];ks=[];s=a
    for c0,c1 in CUTS.get(n,[]): ks.append((s,refine(n,c0)));s=refine(n,c1)
    ks.append((s,b))
    # split at answer points (r4) so holds can be inserted
    if n==4:
        nk=[]
        for s0,s1 in ks:
            pts=[]
            for t in ANS:
                if s0<t<s1:
                    # onset of "The": first frame after t-0.3 where energy > -38 dBFS within the long word
                    i=int(t*100)-10;j=int(t*100)+200;on=i+int(np.argmax(E[n][i:j]>-38))
                    pts.append(on/100-0.12)
            for p in pts: nk.append((s0,p,'hold')) ;s0=p
            nk.append((s0,s1,None))
        ks=nk
    else: ks=[(p,q,None) for p,q in ks]
    # silence compression
    sil=E[n]<-44
    for s0,s1,tag in ks:
        i=int(s0*100);j=int(s1*100);s=s0;k=i
        while k<j:
            if sil[k]:
                m=k
                while m<j and sil[m]: m+=1
                if (m-k)/100>0.5 and k>i and m<j:
                    items.append(dict(src=n,a=s,b=k/100+0.17));s=m/100-0.15
                k=m
            else: k+=1
        # trailing silence before a hold: trim to 0.25
        if tag=='hold':
            k=j
            while k>i and sil[k-1]: k-=1
            items.append(dict(src=n,a=s,b=min(s1,k/100+0.25)));items.append(dict(src=n,hold=HOLD,a=min(s1,k/100+0.25)))
        else: items.append(dict(src=n,a=s,b=s1))
# frame align + timeline
t=0;out=[]
for it in items:
    if 'hold' in it: nf=round(it['hold']*FPS)
    else:
        nf=round((it['b']-it['a'])*FPS)
        if nf<2: continue
        it['b']=it['a']+nf/FPS
    it['o']=t;it['n']=nf;t+=nf/FPS;out.append(it)
NF=sum(i['n'] for i in out)
parts=[]
for it in out:
    if 'hold' in it: parts.append(np.zeros(it['n']*1600,np.float32));continue
    x=X[it['src']];seg=x[int(it['a']*SR):int(it['a']*SR)+it['n']*1600].copy()
    if len(seg)<it['n']*1600: seg=np.pad(seg,(0,it['n']*1600-len(seg)))
    f=int(.008*SR);seg[:f]*=np.linspace(0,1,f);seg[-f:]*=np.linspace(1,0,f);parts.append(seg)
v=np.concatenate(parts);y=(np.clip(v,-1,1)*32767).astype(np.int16)
o=wave.open(R+'p/voice_raw.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.tobytes());o.close()
FIX={'philipsenglish':'phillipsenglish','Cuse':'Choose','practice':'practise','recognize':'recognise','Their':'The','that aim':'the aim'}
words=[]
for n in (1,2,3,4):
    W=[q for s in json.load(open(R+f'w/r{n}.tr.json')) for q in s['words']]
    for q in W:
        best=None
        for it in out:
            if it['src']!=n or 'hold' in it: continue
            ov=min(q['e'],it['b'])-max(q['s'],it['a'])
            if ov>0.04 and (best is None or ov>best[0]): best=(ov,it)
        if not best: continue
        it=best[1];ws=q['w'].strip()
        for k,v2 in FIX.items(): ws=ws.replace(k,v2)
        words.append(dict(w=ws,s=it['o']+max(q['s'],it['a'])-it['a'],e=it['o']+min(q['e'],it['b'])-it['a'],src=n,st=q['s']))
holds=[dict(o=it['o'],n=it['n']) for it in out if 'hold' in it]
starts={n:min(it['o'] for it in out if it['src']==n) for n in (1,2,3,4)}
json.dump(dict(items=out,NF=NF,words=words,holds=holds,starts=starts),open(R+'p/edl.json','w'))
print(NF,NF/FPS,len(out),'holds',len(holds),starts)
