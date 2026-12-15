import json,re
segs=json.load(open('w/segs.json'))
def load(k):
    t=json.load(open(f'w/{k}tr.json'));return [dict(w=w['w'].strip(),s=w['s'],e=w['e']) for s in t for w in s['words']]
A=load('A');B=load('B')
def sub(L,i,new):  # replace L[i] text
    L[i]['w']=new
A[42]['w']='Avengers:';A[292]['w']='Superman,';A[294]['w']='example,';A[296]['w']='kryptonite.';A[297]['w']='In'
A[241]['w']='particularly';A[298]['w']='English,';A[299]['w']='we';A[461]['w']='Doctor';A[473]['w']='expression';A[473]['s']=A[473]['s'];A[473]['e']=A[475]['e'];A[474]['w']=None;A[475]['w']=None
A[466]['w']='example,'
B[44]['w']='12.';B[45]['w']='Brilliant';B[109]['w']='lose.';B[110]['w']='The';B[111]['w']='team';B[112]['w']='knew';B[113]['w']='they'
B[195]['w']='of';B[286]['w']='is';B[302]['w']='trying';B[342]['w']=None;B[383]['w']='phillipsenglish.com';B[383]['e']=B[384]['e'];B[384]['w']=None;B[388]['w']='resources.'
# remove scene words
for L in (A,B):
    for w in L:
        if w['w'] and w['w'].lower().strip('.') in ('scene',): w['w']=None
src={'A':A,'B':B}
out=[];o=0
for k,a,b in segs:
    for w in src[k]:
        if not w['w']: continue
        if (a/30-0.05<=w['s']<b/30) or (w['s']<a/30 and w['e']>a/30+0.05 and not any(a2/30<=w['s']<b2/30 for k2,a2,b2 in segs if k2==k)):
            s=o/30+max(0,w['s']-a/30);e=o/30+min(b/30,w['e'])-a/30
            out.append(dict(w=w['w'],s=round(s,3),e=round(max(e,s+0.08),3)))
    o+=b-a
N=o
# drop words from removed chunks: e.g. 'So let's have' removed by cut already
print(len(out));print(' '.join(w['w'] for w in out))
json.dump(dict(N=N,W=out),open('w/words.json','w'))
