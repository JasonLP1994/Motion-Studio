import json,re
W={f:[w for q in json.load(open(f'w/tr{f}.json')) for w in q['words']] for f in '4321'}
_f=W['3'];_i=next(i for i,w in enumerate(_f) if w['w'].strip()=='it' and 131.2<w['s']<131.7)
if _f[_i+1]['w'].strip()=='Notice':
    _f[_i].update(s=131.30,e=131.50);_f.insert(_i+1,dict(w=' tomorrow.',s=131.50,e=131.95,p=1));_f[_i+2]['s']=133.0
for w in W['2']:   # tidy times round the "mull over it, or" slip
    if w['w'].strip()=="I'll" and 55.8<w['s']<55.9: w['s']=55.95
    if w['w'].strip()=='is' and 52<w['s']<52.1: w.update(s=52.5,e=52.9)
# split points: sentence ends by whisper + true sentence breaks it missed
extra={'4':['leave','worries','us','late','worries','earlier','worries','natural.'],'3':[],'2':[],'1':[]}
def sents(f,force):
    out=[];cur=[]
    for i,w in enumerate(W[f]):
        cur.append(w);t=w['w'].strip()
        if re.search(r'[.?!]$',t) or any(a<=w['e']<=b and t.lower().strip(',.')==k for k,a,b in force): out.append(cur);cur=[]
    if cur: out.append(cur)
    return out
if __name__=='__main__':
    for f in '4321':
        for w in W[f]:
            if (f=='4' and 129<w['s']<159) or (f=='3' and (w['s']<4.6 or 129<w['s']<133 or 143<w['s'])) or (f=='2' and (w['s']<12 or w['s']>155)) or (f=='1' and (w['s']<2 or 26<w['s']<29 or 43<w['s']<46 or 108<w['s']<119)): print(f,w['s'],w['e'],w['w'],w['p'])
