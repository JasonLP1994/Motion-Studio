import cv2,numpy as np,json,subprocess
from comp import graphics,desat
FM=json.load(open('final_map.json'));H=FM['H'][0];HL=FM['HL'];N=11497
lst=[]
for i in range(N):
    if i==H: lst+=[f'holdfr/ov/h{j:04d}.png' for j in range(HL)]
    lst.append(f'fr/ov/{i:05d}.png')
with open('ovlist.txt','w') as f:
    for p in lst: f.write(f"file '{p}'\nduration 0.0333333\n")
    f.write(f"file '{lst[-1]}'\n")
dec=subprocess.Popen(['ffmpeg','-v','error','-i','base.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','3840x2160','-r','30','-i','-','-f','concat','-safe','0','-i','ovlist.txt',
 '-filter_complex','[1:v]fps=30,format=rgba[o];[0:v][o]overlay=format=auto:shortest=1,noise=alls=7:allf=t,vignette=PI/4.5,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-r','30',
 '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','fin_v.mp4'],stdin=subprocess.PIPE)
last=None
for i in range(N):
    b=dec.stdout.read(3840*2160*3)
    if len(b)<3840*2160*3: print('short',i);break
    fr=desat(np.frombuffer(b,np.uint8).reshape(2160,3840,3))
    at=cv2.imread(f'fr/at/{i:05d}.png',cv2.IMREAD_UNCHANGED)
    fr=graphics(fr,i,at)
    if i==H:
        hat=cv2.imread('holdfr/at/h0000.png',cv2.IMREAD_UNCHANGED)
        for j in range(HL): enc.stdin.write(last.tobytes())
    enc.stdin.write(fr.tobytes());last=fr
    if i%1000==0: print(i,flush=True)
enc.stdin.close();enc.wait();print('FINAL DONE')
