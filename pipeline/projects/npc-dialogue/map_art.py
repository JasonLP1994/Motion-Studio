"""Original night-city map for the 'fast travel' transitions."""
from lib import *
def make():
    W,H=5200,3400;rng=np.random.default_rng(7);im=Image.new('RGB',(W+2600,H+1800),(16,12,34));dd=ImageDraw.Draw(im)
    class DD:
        def polygon(s,p,**k):dd.polygon([(x+1300,y+900) for x,y in p],**k)
        def line(s,p,**k):dd.line([(x+1300,y+900) for x,y in p],**k)
        def rectangle(s,p,**k):dd.rectangle([p[0]+1300,p[1]+900,p[2]+1300,p[3]+900],**k)
    d=DD()
    a=math.radians(-13);ca,sa=math.cos(a),math.sin(a);rot=lambda x,y:(W/2+(x-W/2)*ca-(y-H/2)*sa,H/2+(x-W/2)*sa+(y-H/2)*ca)
    xs=[-2700];ys=[-2700]
    while xs[-1]<W+2700:xs.append(xs[-1]+int(rng.choice([150,190,230,280])))
    while ys[-1]<H+2700:ys.append(ys[-1]+int(rng.choice([130,160,200,240])))
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            g=26 if i%4==0 else 13;h=26 if j%4==0 else 13;x0,x1,y0,y1=xs[i]+g,xs[i+1]-12,ys[j]+h,ys[j+1]-12
            if x1-x0<30 or y1-y0<30:continue
            r=rng.random();c=(26,64,56) if r<.07 else [(40,32,72),(46,36,80),(36,29,66),(52,40,88)][rng.integers(4)]
            d.polygon([rot(x0,y0),rot(x1,y0),rot(x1,y1),rot(x0,y1)],fill=c)
            if r>.07 and rng.random()<.75:   # building footprints
                for _ in range(rng.integers(1,4)):
                    bw=rng.uniform(.25,.5)*(x1-x0);bh=rng.uniform(.25,.5)*(y1-y0);bx=rng.uniform(x0+6,x1-bw-6);by=rng.uniform(y0+6,y1-bh-6);k=rng.integers(8,26);d.polygon([rot(bx,by),rot(bx+bw,by),rot(bx+bw,by+bh),rot(bx,by+bh)],fill=(c[0]+k,c[1]+k,c[2]+k))
    for i in range(0,len(xs),4):d.line([rot(xs[i],-2700),rot(xs[i],H+2700)],fill=(214,60,150),width=9)
    for j in range(0,len(ys),4):d.line([rot(-2700,ys[j]),rot(W+2700,ys[j])],fill=(120,70,190),width=9)
    # bay
    co=[(W*.60+260*math.sin(y/420)+130*math.sin(y/170)+(y-H*.5)*.18,y) for y in range(-1000,H+1000,20)]
    d.polygon(co+[(W+1400,H+1000),(W+1400,-1000)],fill=(10,30,62));d.line(co,fill=(60,190,230),width=12,joint='curve')
    for k in range(1,4):d.line([(x+k*46,y) for x,y in co],fill=(14,42+k*2,78),width=4)
    isl=[(W*.84+330*math.cos(t)*(1+.18*math.sin(3*t)),H*.36+300*math.sin(t)*(1+.12*math.cos(5*t))) for t in np.linspace(0,2*math.pi,80)];d.polygon(isl,fill=(46,36,80));d.line(isl+isl[:1],fill=(60,190,230),width=10)
    d.line([(W*.575,H*.447),(W*.80,H*.38)],fill=(255,160,60),width=16)
    for _ in range(9):
        x,y=isl[0][0]-330+rng.uniform(-200,200),H*.36+rng.uniform(-190,190);d.rectangle([x-40,y-28,x+40,y+28],fill=(74,60,118))
    g=im.filter(ImageFilter.GaussianBlur(16));a_=np.asarray(im).astype(np.float32);b=np.asarray(g).astype(np.float32);o=np.clip(a_*.95+b*.45,0,255).astype(np.uint8);np.save(R+'map.npy',o);Image.fromarray(o).resize((1300,850)).save(R+'w/map.jpg')
PIN={'4':(1500,1000),'3':(1180,2320),'2':(2620,2560),'1':(4280,1180)}
MID={('4','3'):[(1500,1000),(1010,1130),(900,1900),(1180,2320)],('3','2'):[(1180,2320),(1700,2700),(2200,2250),(2620,2560)],('2','1'):[(2620,2560),(2900,1900),(3300,1500),(4280,1180)]}
if __name__=='__main__':make()
