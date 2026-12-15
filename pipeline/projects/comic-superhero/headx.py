import json,subprocess,numpy as np,cv2
segs=json.load(open('w/segs.json'));Z=json.load(open('zoom.json'));w,h=384,216
F={}
for k in 'AB':
    r=subprocess.run(['ffmpeg','-v','error','-i',f'dl/{k}.mp4','-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    F[k]=np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
# scenes by source ranges
SCN={'A':[(0,52.4),(52.4,130.6),(130.6,240)],'B':[(0,103.7),(103.7,999)]}
plates={}
for k,rs in SCN.items():
    for i,(a,b) in enumerate(rs):
        fr=F[k][int(a*30)+15:min(len(F[k]),int(b*30))-15:25];plates[(k,i)]=np.median(fr,axis=0).astype(np.int16)
xs=[]
for k,a,b in segs:
    for f in range(a,b):
        t=f/30;si=[i for i,(x0,x1) in enumerate(SCN[k]) if x0<=t<x1][0]
        d=np.abs(F[k][min(f,len(F[k])-1)].astype(np.int16)-plates[(k,si)]).sum(2)>50
        d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        ys,xx=np.nonzero(d)
        if len(ys)<300: xs.append(np.nan);continue
        top=ys.min();sel=ys<top+h*0.18;xs.append(xx[sel].mean()/w*3840)
xs=np.array(xs);i=np.arange(len(xs));ok=~np.isnan(xs);xs=np.interp(i,i[ok],xs[ok])
k=45;xs=np.convolve(np.pad(xs,(k//2,k//2),mode='edge'),np.ones(k)/k,'valid')
cw=3490;xb=[(x-251)*3840/cw if z!=1.0 else x for x,z in zip(xs,Z)]
json.dump([round(float(v),1) for v in xb],open('headx.json','w'));print(len(xb),np.round(xb[::600]))
