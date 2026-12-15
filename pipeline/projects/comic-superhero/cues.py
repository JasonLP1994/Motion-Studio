import json,re
d=json.load(open('w/words.json'));W=d['W']
n=lambda s:re.sub(r"[^a-z0-9'%]","",s.lower().replace('’',"'"))
toks=[n(w['w']) for w in W]
C={};pos=0
L=[('hello','Hello everyone'),('name','my name is Jason'),('horizon','Avengers Doomsday on the horizon'),('ten','10 English idioms'),('heroes','superheroes and villains'),('villains0','villains'),('everyday','everyday conversations'),('remember0','how many you can remember'),('start',"Right let's get started"),
('i1','save the day'),('i1m','To save the day means'),('i1e','A colleague lends you'),('i1e2',"they've saved the day"),
('i2','come to the rescue'),('i2m','This simply means'),('i2e','My car broke down'),('i2e2','came to the rescue'),
('i3p','Now what about situations'),('i3','rise to the occasion'),('i3m','It means to perform'),('i3e','Despite having very little'),('i3e2','rose to the occasion'),('i3pro','particularly useful expression'),
('three','So those are the first three'),('villains','But what about the villains'),
('i4p','Even the most powerful'),('krypt','kryptonite'),('i4','Achilles heel'),('greek','Greek mythology'),('i4e',"I'm confident speaking"),('i4e2','is my Achilles heel'),('pw','For me it\'s remembering passwords'),('pw2','Apparently using the same password'),
('i5','trick up your sleeve'),('i5m','It means to have a secret'),('i5e','Imagine you\'re negotiating'),('i5e2',"don't worry I've got"),('i5e3',"They're suggesting"),
('i6p','Now imagine someone so powerful'),('i6','force to be reckoned with'),('likeme','Like me'),('doom','Doctor Doom'),('i6e','Since entering the European'),('i6e2','has become a force'),
('plan','Now let\'s look at some expressions'),
('i7p','Have you ever continued'),('i7','fighting a losing battle'),('i7e',"For example I'm fighting"),('inbox','I deleted 10 emails'),('inbox2','received 12'),('brill','Brilliant system'),
('i8p','But sometimes despite'),('i8','against all odds'),('i8e','Against all odds the team'),('i8m','The expression emphasises'),
('i9p',"Now there's an important difference"),('i9','going down fighting'),('i9m','Going down fighting emphasises'),('i9e','The team knew'),('i9e2','go down fighting'),
('i10p','And finally one of my favourite'),('i10','the tables have turned'),('i10m','Imagine someone has the advantage'),('i10m2','Suddenly the person'),('i10e','For example our competitors'),('i10e2','the tables have turned'),('i10u','We use this expression when'),
('covered',"So we've covered all 10"),('quiz',"Let's find out"),('q1','Imagine someone is extremely'),('q1q','Which expression would you use'),('q1a','An Achilles heel'),('q2','Now imagine you\'re in a difficult'),('q2a',"You've got a trick"),('q3','And finally nobody expects'),('q3a',"You've succeeded against"),
('score','How many did you get right'),('und','Now understanding these'),('choose','choose two or three'),('passive','That\'s how you turn passive'),('fav','let me know your favourite'),('sub',"don't forget to subscribe"),('web','phillipsenglish.com'),('thanks','Thanks for watching'),('peace','Peace')]
for k,ph in L:
    p=[n(x) for x in ph.split()]
    for i in range(pos,len(toks)):
        if toks[i:i+len(p)]==p:
            C[k]=W[i]['s'];C[k+'_e']=W[i+len(p)-1]['e'];pos=i+1;break
    else: print('MISS',k)
caps=[];cur=[]
for w in W:
    cur.append(w)
    if w['w'][-1] in '.?!' or (w['w'][-1] in ',:' and len(cur)>=4) or len(cur)>=7: caps.append(cur);cur=[]
if cur: caps.append(cur)
d['C']=C;d['caps']=caps
open('g/data.js','w').write('window.DATA='+json.dumps(d)+';')
print(len(caps),d['N'],d['N']/30)
print({k:v for k,v in C.items() if not k.endswith('_e')})
