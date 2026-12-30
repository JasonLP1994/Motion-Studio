import subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
CX0,CW=760,2560;SC={'A0':('A',53.5,76),'A1':('A',131.5,95),'B0':('B',2,100),'B1':('B',105,48)}
def one(q):
    n,(k,a,d)=q;r=subprocess.run(['ffmpeg','-v','error','-threads','1','-skip_frame','nokey','-ss',str(a),'-i',f'../dl/{k}.mp4','-t',str(d),'-an','-vsync','0','-vf',f'crop={CW}:48:{CX0}:0','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;x=np.frombuffer(r,np.uint8).reshape(-1,48,CW,3);return n,np.median(x,0).astype(np.uint8),len(x)
with ThreadPoolExecutor(4) as ex:R=list(ex.map(one,SC.items()))
print([(n,c) for n,_,c in R]);np.savez('plate.npz',**{n:p for n,p,_ in R})
