import json,re
d=json.load(open('w/words.json'));W=d['W'];K=json.load(open('w/segs.json'))
def m(x):
    o=0
    for a,b in K:
        if x<a/30: return o/30
        if x<=b/30: return o/30+(x-a/30)
        o+=b-a
    return o/30
SC=[round(m(x),3) for x in (75.24,230.97,350.27,477.6)]
H=round(m(json.load(open('w/hold.json'))['hold_src'])*30)
n=lambda s:re.sub(r"[^a-z0-9'%/ɪ-]","",s.lower().replace('’',"'"))
toks=[n(w['w']) for w in W];C={};pos=0
L=[('h1','Worked'),('h2','Watched'),('h3','Played'),('three','Three words'),('wid','work-id'),('wid2','watch-id'),('wid3','play-id'),('prob','pronunciation problem'),('case','investigating the mysterious case'),('hello','Hello everyone'),('jason',"I'm Jason"),('common','most common mistakes'),('ways','three different ways'),('sus','three suspects'),('st','/t/'),('sd','/d/'),('sid','/ɪd/'),('job','each has a very specific job'),('exam',"Let's examine the evidence"),
('t0','The /t/ sound'),('t1','Take the word watched'),('t1b','We pronounce it watched'),('t1c','not watch-id'),('trule',"Here's the rule"),('tvl','voiceless sound'),('tpron',"it's pronounced /t/"),('tex',"Let's look at some examples"),('e1','Watch, watched'),('e2','Work, worked'),('e3','Help, helped'),('e4','Laugh, laughed'),('nosyl',"Notice that we're not adding"),('tsent','Try this sentence. I worked late'),('tcount','One syllable in worked'),('noext','No extra syllable'),('eff',"We're trying to keep"),
('d0','suspect number two'),('d1','Take the word played'),('d1c','not play-id'),('dvd','ends in a voiced sound'),('dpron','is pronounced /d/'),('vmean','A voiced sound means'),('test',"Here's a quick test"),('sss','"sss"'),('zzz','"zzz"'),('feel','You should feel vibration'),('vs',"That's a voiced sound"),('dex','more evidence'),('f1','Play, played'),('f2','Call, called'),('f3','Clean, cleaned'),('f4','Enjoy, enjoyed'),('dsent','I called the client'),('down','Two suspects down'),
('i0','Case file number three'),('ifinal',"Now we've reached our final"),('iadds','actually adds another syllable'),('ipr','We pronounce -ed as'),('irule','When the original verb ends'),('g1','Want, wanted'),('g2','Need, needed'),('g3','Start, started'),('g4','Decide, decided'),('listen','Listen carefully'),('c1','Want has one syllable'),('c2','Wanted has two'),('c3','Decide has two'),('c4','Decided has three'),('correct','This time the extra syllable'),('isent','I needed some information'),('valid','Finally an extra syllable'),
('sp',"We're looking at sounds"),('like','Take like'),('silent','The final e is silent'),('k','the last sound is /k/'),('liked',"That's why liked ends"),('like2','Like, liked'),('live','Now take live'),('v','The final sound is /v/'),('lived','So lived ends'),('same','Same written ending'),('rule',"Here's the complete rule"),('r1','T or D sound use'),('r2','Another voiceless sound'),('r3','Another voiced sound'),('rall',"Three rules"),
('ident',"Right, we've identified"),('quiz',"let's see if you've been paying"),('six',"I'll give you six words"),('decide','Decide whether the ending'),('w1','Helped.'),('w2','Called.'),('w3','Decided.'),('w4','Watched.'),('w5','Cleaned.'),('w6','Invited.'),('reveal',"Let's reveal the answers"),('a1','Helped.'),('a2','Called.'),('a3','Decided.'),('a4','Watched.'),('a5','Cleaned.'),('a6','Invited.'),('score','How many did you get right'),
('final','Now for the final piece'),('read','Read the sentence aloud'),('sent','I arrived at the office'),('sent2','I called a client'),('break',"Let's break it down"),('b1','Arrived.'),('b2','Checked.'),('b3','Started.'),('b4','Called.'),('b5','Finished.'),('b6','Needed.'),('three2','Three different pronunciations'),('ret',"Now let's return to our original"),('o1','Work.'),('o2','Worked.'),('o3','Play.'),('o4','Played.'),('o5','Want.'),('o6','Wanted.'),('closed','And that, ladies and gentlemen'),('rem','Remarkable'),('web','phillipsenglish.com.'),('sub','Subscribe for more'),('det','detective score'),('bye','Thanks for watching'),('peace','Peace')]
for k,ph in L:
    p=[n(x) for x in ph.split()]
    for i in range(pos,len(toks)):
        if toks[i:i+len(p)]==p: C[k]=W[i]['s'];C[k+'_e']=W[i+len(p)-1]['e'];pos=i+1;break
    else: print('MISS',k,ph)
caps=[];cur=[]
for w in W:
    cur.append(w)
    if w['w'][-1] in '.?!' or (w['w'][-1] in ',:' and len(cur)>=4) or len(cur)>=7: caps.append(cur);cur=[]
if cur: caps.append(cur)
caps=[c for c in caps if c]
d['C']=C;d['caps']=caps;d['SC']=SC;d['HOLD']=H
open('g/data.js','w').write('window.DATA='+json.dumps(d,ensure_ascii=False)+';')
print('SC',SC,'HOLD',H/30);print({k:v for k,v in C.items() if not k.endswith('_e')})
