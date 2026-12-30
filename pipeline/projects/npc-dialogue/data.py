import json,re
from lib import *
D=json.load(open(R+'edl.json'))
FIX={24:"It means you're prepared and ready to start or leave.",25:"And finally, no worries.",26:"We use this expression to reassure someone or respond casually when someone apologises or thanks us.",27:"Sorry, I'm a little late.",28:"No worries.",
37:"Imagine you're deciding where to go for dinner, your friends ask whether you'd prefer Italian or Chinese food.",49:"Our next expression is particularly common in British English, fair enough.",91:"Situation three, your colleague asked you to take another project but you've already got an overwhelming amount of work.",
84:"Situation one."}
def words(p):
    W=D[p]['words'];by={}
    i=next((i for i,w in enumerate(W) if w['n']==42 and w['w']=='weekend,'),None)
    if i:   # the transcript missed "wrong"
        o=W[i-1]['s']-57.00;W[i-1]['e']=o+57.16;W[i]['s']=o+57.36;W.insert(i,dict(w='wrong',s=o+57.16,e=o+57.36,n=42))
    for w in W:by.setdefault(w['n'],[]).append(w)
    for n,t in FIX.items():
        if n in by:
            q=t.split();assert len(q)==len(by[n]),(n,len(q),len(by[n]),[x['w'] for x in by[n]])
            for a,b in zip(by[n],q):a['w']=b
    for w in W:
        w['w']=w['w'].replace('Philips','Phillips').replace('phillipsenglish.com','phillipsenglish.com')
        if w['s']>=w['e']:w['e']=w['s']+.08
    return W
WH=words('hook');WM=words('main')
nz=lambda s:re.sub(r"[^\w£.]","",s.lower()).strip('.')
def cue(W,line,ph=None,end=False,k=0):
    L=[w for w in W if w['n']==line]
    if not ph:return L[-1]['e'] if end else L[0]['s']
    p=[nz(x) for x in ph.split()];hits=[i for i in range(len(L)-len(p)+1) if [nz(x['w']) for x in L[i:i+len(p)]]==p]
    if not hits:raise Exception((line,ph,[x['w'] for x in L]))
    i=hits[k];return L[i+len(p)-1]['e'] if end else L[i]['s']
# n, first line, last line, big text (lines), hot phrase, rows: (kind, tag, text, line, cue phrase)
EX=[
(1,10,14,('I GET IT',),'I get it',[('npc','NPC','I understand.',10,'I understand'),('BIG',10,'I get it'),('note','','You’ve understood something',14,'showing'),('them','FRIEND','“The meeting’s been cancelled.”',12,'someone'),('you','YOU','“Ah, I get it.”',13,'ah')]),
(2,15,19,('NO IDEA',),'No idea',[('npc','NPC','I don’t know.',15,"I don't"),('BIG',15,'no idea'),('note','','Informal, direct, very common',19,'informal'),('them','FRIEND','“What time does the meeting start?”',16,'what time'),('you','YOU','“No idea. Nobody told me.”',17,None)]),
(3,20,24,('I’M GOOD TO GO',),'I’m good to go',[('npc','NPC','I’m ready.',21,"I'm ready"),('BIG',20,"I'm good"),('note','','Prepared and ready to start or leave',24,'prepared'),('them','FRIEND','“Have you packed your bag?”',22,'your friend'),('you','YOU','“Yeah, I’m good to go.”',23,'yeah')]),
(4,25,28,('NO WORRIES',),'No worries',[('BIG',25,'no worries'),('note','','Reassure someone, or reply to thanks',26,'reassure'),('them','FRIEND','“Sorry, I’m a little late.”',27,None),('you','YOU','“No worries.”',28,None)]),
(5,36,39,('IT’S YOUR CALL',),'it’s your call',[('npc','NPC','It is your decision.',36,'it is'),('BIG',36,"it's your"),('note','','The other person decides',39,'the other'),('them','FRIENDS','“Italian or Chinese food?”',37,"you'd prefer"),('you','YOU','“I don’t mind, it’s your call.”',38,'I')]),
(6,40,43,('I MESSED UP',),'I messed up',[('BIG',40,'I messed'),('note','','Informal: “I’ve made a mistake”',41,'admitting'),('you','YOU','“I messed up the booking.”',42,'I messed'),('npc','FORMAL','I made an error.',43,'I made')]),
(7,44,48,('IT’S NOT MY THING',),'it’s not my thing',[('BIG',44,"it's not"),('note','','It doesn’t interest you',45,'something'),('them','FRIEND','“Do you enjoy playing golf?”',46,'you'),('you','YOU','“Not really, it’s not my thing.”',47,'not')]),
(8,49,54,('FAIR ENOUGH',),'Fair enough',[('BIG',49,'fair'),('note','','They have a reasonable point',50,'someone'),('them','WORKMATE','“Can we postpone the meeting?”',51,'they prefer'),('you','YOU','“Fair enough. Let’s do it tomorrow.”',52,'fair'),('note','','It doesn’t always mean “I agree”',53,"doesn't")]),
(9,58,62,('I’M SNOWED UNDER',),'I’m snowed under',[('npc','NPC','I’m extremely busy.',59,"I'm extremely"),('BIG',58,"I'm snowed"),('note','','An overwhelming amount of work',60,'overwhelming'),('you','YOU','“I’m absolutely snowed under at the moment.”',61,"I'm")]),
(10,63,66,('I’LL MULL IT OVER',),'I’ll mull it over',[('BIG',63,"I'll mull"),('note','','Think carefully before deciding',64,'carefully'),('them','BOSS','“We’d like to offer you the job.”',65,'offered'),('you','YOU','“It’s an interesting opportunity, I’ll mull it over.”',66,"it's")]),
(11,68,72,('YOU’VE GOT','YOURSELF A DEAL'),'You’ve got yourself a deal',[('BIG',68,"you've"),('note','','Accept an offer or agree',69,'accept'),('them','SELLER','“I can offer it to you for £200.”',71,'I'),('you','YOU','“You’ve got yourself a deal.”',72,"you've")]),
(12,74,79,('LET’S PLAY IT','BY EAR'),'let’s play it by ear',[('BIG',74,"let's"),('note','','Decide as things develop, no fixed plan',76,'deal'),('them','FRIEND','“What if the weather’s bad?”',77,"you're",1),('you','YOU','“Let’s play it by ear and decide when we get there.”',78,"let's")]),
]
QZ=[(84,85,86,87,'Your friend asks: are you ready to leave?',["I'm snowed under","I'm good to go","it's your call"],1),
(88,88,89,90,'You’re offered a job, but need time to consider it.',['no worries','I messed up',"I'll mull it over"],2),
(91,91,92,93,'Another project? You’re already overwhelmed with work.',None,"I'm snowed under"),
(94,94,95,96,'Plans with a friend, but nobody wants to decide yet.',None,"Let's play it by ear")]
A12=[' '.join(e[3]) for e in EX]
