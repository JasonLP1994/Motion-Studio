import json,re,sys
P='/tmp/claude-0/s/749570254930/scratchpad/v14/p/'
src=open(P+'gfx.py').read().split("if __name__=='__main__':")[0];G={};exec(src,G)
T=G['T'];ST=G['ST'];IT=G['IT'];FPS=30;WD=G['WD'];NF=G['NF']
CW=json.load(open(P+'capwords.json'))
# ---- B-roll (phrase in edl words, src, clip, clip_in, min,max dur)
BR=[('studying for',1,9011,3),
('working all day',2,24063,6),('thinking about lunch',2,28897,1),('delighted to hear',2,46755,1),
('she was furious',2,47968,2),('forgetting to reply',2,8744,1),('decided not to bring',2,47574,3),
('international team',3,4844,2),('enormous growth',3,5396,2),('service at',3,4672,3),('artificial intelligence',3,20961,2),
('fascinating documentary',4,14648,1)]
words={i:w for i,w in enumerate(WD)}
def phrase_span(ph,src):
    p=ph.split();tx=G['txt']
    for i in range(len(WD)-len(p)+1):
        if WD[i]['src']==src and all(tx[i+k].startswith(p[k]) for k in range(len(p))):
            # extend to end of sentence-ish: up to 3.2 s or next long gap
            j=i+len(p)-1;s=WD[i]['s']
            while j+1<len(WD) and WD[j+1]['s']-WD[j]['e']<0.35 and WD[j+1]['e']-s<3.2 and WD[j]['w'][-1] not in '.?!': j+=1
            return s,WD[j]['e']
    raise Exception(ph)
HOLD=[(h['o'],h['o']+h['n']/FPS) for h in G['D']['holds']]
brolls=[]
for ph,s,clip,cin in BR:
    a,b=phrase_span(ph,s);a-=0.12;b=max(b+0.25,a+1.6);b=min(b,a+3.4)
    for h0,h1 in HOLD:  # never over a countdown
        if a<h1 and b>h0: b=min(b,h0)
    if b-a>=1.2: brolls.append(dict(a=round(a*FPS)/FPS,b=round(b*FPS)/FPS,clip=clip,cin=cin,ph=ph))
# ---- shots: split items > 5 s at word gaps, assign framing
SHOTS={'W':(1.0,1.03,0.45,0.30),'M':(1.17,1.19,0.45,0.30),'C':(1.32,1.32,0.45,0.28),'ZI':(1.0,1.15,0.45,0.29),'ZO':(1.22,1.0,0.45,0.29),'MR':(1.14,1.16,0.41,0.30)}
PAT=['W','M','C','W','MR','C','M','ZI','W','C','M','W','MR','C','ZO','M']
segs=[];pi=0;prev=None
for k,it in enumerate(IT):
    o=it['o'];n=it['n']
    if 'hold' in it:
        segs.append(dict(item=k,o=o,n=n,shot='HOLD'));continue
    cuts=[0]
    # internal split points at word gaps
    ws=[w for w in WD if o<=w['s']<o+n/FPS]
    t=0;last=0
    for a_,b_ in zip(ws,ws[1:]):
        g0=(a_['e']-o);gap=b_['s']-a_['e']
        if g0-last>=3.5 and gap>0.12 and (o+n/FPS)-(b_['s'])>1.8 and (g0-last>=5.5 or (gap>0.22 and g0-last>=4.0)) or (g0-last>=6.0 and (o+n/FPS)-(b_['s'])>1.5):
            cut=round(((a_['e']+b_['s'])/2-o)*FPS)
            if cut-cuts[-1]>=45: cuts.append(cut);last=cut/FPS
    cuts.append(n)
    for c0,c1 in zip(cuts,cuts[1:]):
        sh=PAT[pi%len(PAT)];pi+=1
        if sh==prev: sh=PAT[pi%len(PAT)];pi+=1
        if it['src']==4 and sh in('C','M','MR') and pi%3: sh='W' if prev!='W' else 'ZI'
        segs.append(dict(item=k,o=o+c0/FPS,n=c1-c0,off=c0,shot=sh));prev=sh
json.dump(dict(brolls=brolls,segs=segs,SHOTS=SHOTS),open('/tmp/claude-0/s/749570254930/scratchpad/v14/p2/plan.json','w'))
lens=[s['n']/FPS for s in segs if s['shot']!='HOLD'];print('shots',len(segs),'max',max(lens),'mean',sum(lens)/len(lens),'brolls',len(brolls),sum(b['b']-b['a'] for b in brolls))
for b in brolls: print(f"{b['a']:7.2f}-{b['b']:6.2f} {b['clip']} {b['ph']}")
