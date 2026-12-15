import json,re
t=json.load(open('w/tr.json'));ws=[dict(w=w['w'].strip(),s=w['s'],e=w['e']) for s in t for w in s['words']]
R={19:'work-id,',20:None,21:'watch-id',22:None,24:'play-id,',25:None,84:'/t/,',85:'/d/',87:'/ɪd/.',123:'watch-id.',223:'play-id.',
 160:'help,',161:'helped,',162:'laugh,',158:'work,',350:'-ed',352:'/ɪd/.',437:'like.',448:'/k/.',455:'/t/.',476:'/v/,',477:'which is',484:'/d/.',
 689:'accompanying',692:'phillipsenglish.com.',693:None,714:'Phillips English.'}
for i,v in R.items(): ws[i]['w']=v
for i,w in enumerate(ws):
    x=w['w']
    if not x: continue
    if x=='One' and 264<w['s']<266: w['w']='Want'
    if x=='compete': w['w']='complete'
    if x=='voice' and 340<w['s']<342: w['w']='voiced'
    if x=='all,' and 201<w['s']<203: w['w']='call,'
    if x.lower().startswith('scene'): w['w']=None
    if x in ('Philips','Philips.'): w['w']=x.replace('Philips','Phillips')
    if x=='ED' : w['w']='-ed'
    if x=='E' and 298<w['s']<299: w['w']='e'
for i,w in enumerate(ws):
    if w['w']=='Play,' and 198<w['s']<199: ws[i+1]['w']='played.'
# throat test words fix (176-196)
def at(s,word): 
    for w in ws:
        if abs(w['s']-s)<0.05: w['w']=word;return
at(182.0,'say');at(184.02,'now');
ws.append(dict(w='"sss".',s=182.4,e=183.6));ws.append(dict(w='"zzz".',s=185.6,e=186.9))
for w in ws:
    if w['w']=='sound.' and abs(w['s']-191.0)<0.05: w['w']='"zzz" sound.'
# replace quiz & breakdown regions
ws=[w for w in ws if w['w'] and not (354<w['s']<425 or 440<w['s']<495)]
def isl(s0,s1,text):
    tk=text.split();d=(s1-s0)/len(tk)
    return [dict(w=x,s=round(s0+i*d,3),e=round(s0+(i+1)*d,3)) for i,x in enumerate(tk)]
M=[]
M+=isl(354.3,356.6,"Now, let's see if you've been paying attention.")+isl(357.6,358.6,"I'll give you six words.")
M+=isl(363.52,365.18,"Decide whether the ending is")+isl(364.9,365.2,"/t/,")+isl(365.94,366.22,"/d/")+isl(366.57,367.13,"or /ɪd/.")
for s,x in [(368.12,'Helped.'),(372.02,'Called.'),(374.46,'Decided.'),(377.15,'Watched.'),(379.84,'Cleaned.'),(382.33,'Invited.')]: M+=isl(s,s+0.8,x)
M+=isl(384.48,386.42,"Let's reveal the answers.")
for s,x in [(386.96,'Helped.'),(390.27,'/t/.'),(392.38,'Called.'),(395.04,'/d/.'),(396.61,'Decided.'),(399.28,'/ɪd/.'),(400.88,'Watched.'),(402.06,'/t/.'),(406.44,'Cleaned.'),(420.09,'Invited.')]: M+=isl(s,s+0.6,x)
M+=isl(421.94,423.1,"How many did you get right?")
M+=isl(423.9,425.6,"Now for the final piece of")+isl(440.22,441.69,"Let's break it down.")
for s,x in [(442.75,'Arrived.'),(445.39,'Checked.'),(447.76,'Started.'),(450.45,'Called.'),(456.44,'Finished.'),(458.58,'Needed.')]: M+=isl(s,s+0.9,x)
M+=isl(460.97,463.5,"Three different pronunciations in one sentence.")+isl(464.1,467.2,"Now let's return to our original evidence.")
for s,x in [(477.68,'Work.'),(478.92,'Worked.'),(480.43,'Play.'),(481.57,'Played.'),(483.39,'Want.'),(484.64,'Wanted.')]: M+=isl(s,s+0.75,x)
M+=isl(489.75,493.18,"And that, ladies and gentlemen, is the case of the extra syllable.")
ws=sorted(ws+M,key=lambda w:w['s'])
K=json.load(open('w/segs.json'))
out=[];o=0
for a,b in K:
    for w in ws:
        inside=a/30-0.05<=w['s']<b/30
        spill=w['s']<a/30 and w['e']>a/30+0.05 and not any(a2/30<=w['s']<b2/30 for a2,b2 in K)
        if inside or spill:
            s=o/30+max(0,w['s']-a/30);e=o/30+min(b/30,w['e'])-a/30
            out.append(dict(w=w['w'],s=round(s,3),e=round(max(e,s+0.08),3)))
    o+=b-a
o2=[]
for w in out:
    if o2 and o2[-1]['w']==w['w'] and w['w'] in ('other',): continue
    o2.append(w)
out=o2
FIX={'worked,':'Worked,','played':'played.','three':'Three','now':'Now','you':'You'}
for i,w in enumerate(out):
    if i<4 and w['w'] in ('worked,','played'): w['w']=FIX[w['w']]
    if w['w']=='three' and out[i-1]['w']=='played.': w['w']='Three'
    if w['w']=='now' and out[i-1]['w'].startswith('"sss'): w['w']='Now'
    if w['w']=='you' and out[i-1]['w'].startswith('"zzz'): w['w']='You'
seq=' '.join(w['w'] for w in out)
def rep(a,b):
    global out
    A=a.split();B=b.split()
    for i in range(len(out)-len(A)+1):
        if [x['w'] for x in out[i:i+len(A)]]==A:
            assert len(A)==len(B),(a,b)
            for j in range(len(A)): out[i+j]['w']=B[j]
for a,b in [("The T sound. Our first suspect is T.","The /t/ sound. Our first suspect is /t/."),("it's pronounced T.","it's pronounced /t/."),("adding a T sound.","adding a /t/ sound."),
 ("the D sound.","the /d/ sound."),("is pronounced D.","is pronounced /d/."),("sound use id.","sound use /ɪd/."),("sound use t.","sound use /t/."),("sound use d.","sound use /d/."),
 ("Watch, watched, work, worked, help, helped, laugh, laughed.","Watch, watched. Work, worked. Help, helped. Laugh, laughed."),("call, called, clean, cleaned.","Call, called. Clean, cleaned."),
 ("Worked, watched, played.","Worked. Watched. Played.")]: rep(a,b)
print(len(out),o/30);print(' '.join(w['w'] for w in out))
json.dump(dict(N=o,W=out),open('w/words.json','w'))
