"""Kept lines -> frame-exact cut. Writes edl.json: items(seg/hold/sting/outro), words on the output timeline, line times."""
import json,re,numpy as np,wave
from map import W,sents
F={'4':[('leave',132,133),('worries',135,136),('us',144,145),('late',146,147),('worries',147,148),('earlier',149.5,150.5),('worries',150.5,151.5)],'3':[],'2':[],'1':[]}
LN={};n=0
for f in '4321':
    for s in sents(f,F[f]):
        if n==53 and s[0]['w'].strip()=='Notice': LN[53][1].extend(s);continue   # "Let's do it tomorrow. Notice that ..." = one source line
        n+=1;LN[n]=(f,s)
FPS=30
HOOK=[4,5,6]
MAIN=[3,8]+list(range(9,29))+list(range(34,55))+list(range(58,67))+list(range(68,73))+[74]+list(range(76,80))+[81]+list(range(82,98))+[99,100,101]+list(range(103,109))
HOLDB={87,90,93,96};TRAV={34,58,82}
E={}
for f in '4321':
    w=wave.open(f'a/r{f}.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    k=len(x)//160;x=x[:k*160].reshape(k,160);   # 48k -> 3.33 ms hops
    E[f]=20*np.log10(np.sqrt((x**2).mean(1))+1e-6)
HOP=160/48000
def smooth(v,k=9):return np.convolve(v,np.ones(k)/k,'same')
SM={f:smooth(E[f]) for f in E};FL={f:np.percentile(SM[f],8) for f in E}
TH={f:max(-50,FL[f]+9) for f in E}
def edge(f,a,b,lo,hi):
    """speech bounds for the words a..b, allowed to reach out to lo/hi"""
    v=SM[f]>TH[f]
    i=int(a/HOP);L=int(lo/HOP)
    # walk out while speech
    while i>L and v[i-1:i+1].any(): i-=1
    while not v[i] and i*HOP<a+.6: i+=1
    j=int(b/HOP);H=int(hi/HOP);q=0
    while j<min(H,len(v)-1):
        if v[j]:q=0
        else:q+=1
        if q*HOP>.12:break
        j+=1
    j-=q
    return i*HOP,j*HOP
SKIP=json.load(open('skip.json')) if __import__('os').path.exists('skip.json') else {}
def segs(n):
    f,s=LN[n]
    # contiguous word runs (after removing skipped words)
    ws=[w for w in s if not any(a<=(w['s']+w['e'])/2<b for a,b in SKIP.get(f,[]))]
    prev=[w for w in W[f] if w['e']<=s[0]['s']+.01];nxt=[w for w in W[f] if w['s']>=s[-1]['e']-.01]
    lo=prev[-1]['e'] if prev else 0;hi=nxt[0]['s'] if nxt else s[-1]['e']+.8
    runs=[[ws[0]]]
    for a,b in zip(ws,ws[1:]):
        if any(a['e']-.02<=x0 and x1<=b['s']+.02 for x0,x1 in SKIP.get(f,[])): runs.append([b])
        else: runs[-1].append(b)
    out=[]
    for ri,r in enumerate(runs):
        a,b=edge(f,r[0]['s'],r[-1]['e'],lo if ri==0 else r[0]['s']-.03,max(hi,r[-1]['e']+.02) if ri==len(runs)-1 else r[-1]['e']+.05)
        if ri==0:a=max(a-.07,lo)
        b=b+(.10 if ri==len(runs)-1 else 0)
        # inner silences
        v=SM[f][int(a/HOP):int(b/HOP)]>TH[f];cur=a;i=0;N=len(v)
        while i<N:
            if not v[i]:
                j=i
                while j<N and not v[j]:j+=1
                g=(j-i)*HOP
                if g>.42 and i>0 and j<N: out.append((f,cur,a+i*HOP+.17,r));cur=a+j*HOP-.12
                i=j
            else:i+=1
        out.append((f,cur,b,r))
    return out
def build(order,t0=0,gap=.30):
    items=[];words=[];lines={};t=t0
    for n in order:
        if n in TRAV: items.append(dict(k='travel',o=t,n=66,line=n));t+=66
        if n in HOLDB: items.append(dict(k='hold',o=t,n=90,line=n));t+=90
        lines[n]=t/FPS;S=segs(n)
        for i,(f,a,b,_) in enumerate(S):
            fa=round(a*FPS);fb=round(b*FPS)
            if i==0:fa-=1
            if i==len(S)-1:
                # breathing room between lines comes from real room tone when the source has it
                nx=[w['s'] for w in W[f] if w['s']>=LN[n][1][-1]['e']-.01];lim=(nx[0]-.1 if nx else b+.6)
                fb=max(fb,min(round((b+gap-.12)*FPS),int(lim*FPS)))
            if items and items[-1]['k']=='seg' and items[-1]['f']==f and fa<=items[-1]['a']+items[-1]['n'] and fa>items[-1]['a']: 
                fa=items[-1]['a']+items[-1]['n']   # contiguous
            if fb<=fa:continue
            items.append(dict(k='seg',f=f,a=fa,n=fb-fa,o=t,line=n));t+=fb-fa
        mine=[q for q in items if q['k']=='seg' and q['line']==n]
        for w in LN[n][1]:
            if any(x0<=(w['s']+w['e'])/2<x1 for x0,x1 in SKIP.get(f,[])):continue
            q=max(mine,key=lambda q:min(w['e'],(q['a']+q['n'])/FPS)-max(w['s'],q['a']/FPS));A=q['a']/FPS;B=A+q['n']/FPS;O=q['o']/FPS
            words.append(dict(w=w['w'].strip(),s=round(O+min(max(w['s'],A),B-.1)-A,3),e=round(O+min(max(w['e'],A+.1),B)-A,3),n=n))
    return items,words,lines,t
if __name__=='__main__':
    print({f:(round(float(FL[f]),1),round(float(TH[f]),1)) for f in FL})
    hi=build(HOOK);mi=build(MAIN);print('hook',hi[3]/30,'main',mi[3]/30,'segs',len(hi[0])+len(mi[0]))
    L=mi[2];print({k:round(v,1) for k,v in L.items() if k in(3,34,58,82,99)})
    json.dump(dict(hook=dict(items=hi[0],words=hi[1],lines=hi[2],n=hi[3]),main=dict(items=mi[0],words=mi[1],lines=mi[2],n=mi[3])),open('edl.json','w'))
    lost=[(n,w['w']) for n in HOOK+MAIN for w in LN[n][1] if not any(q['n']==n and q['w']==w['w'].strip() for q in hi[1]+mi[1])];print('lost',lost)
    for w in W['2']:
        if 49.8<w['s']<57.2: print(w['s'],w['e'],w['w'],end=' |')
