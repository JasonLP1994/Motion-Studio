"""Measure each sound effect against the same window without effects: in-band RMS lift (150 ms) and peak vs local voice peak."""
import json,sys,numpy as np,wave
def L(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
a=L(sys.argv[1]);b=L(sys.argv[2]);ev=json.load(open(sys.argv[1]+'.events.json'));SR=48000
def band(x,lo=300,hi=6000):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X[(f<lo)|(f>hi)]=0;return np.fft.irfft(X,len(x))
rows=[]
for t,d,rel in ev:
    i=int(t*SR);w=int(min(d,0.35)*SR)
    if i+w>len(a): continue
    x=band(a[i:i+w]);y=band(b[i:i+w])
    lift=20*np.log10((np.sqrt((x**2).mean())+1e-9)/(np.sqrt((y**2).mean())+1e-9))
    vp=np.abs(b[max(0,i-SR*2):i+SR*2]).max();pk=20*np.log10(np.abs(a[i:i+w]).max()/(vp+1e-9))
    rows.append((t,rel,lift,pk))
for t,rel,lift,pk in rows: print(f"{t:7.2f}s set {rel:4d} dB  in-band lift {lift:5.1f} dB  peak vs nearby voice {pk:5.1f} dB")
l=[r[2] for r in rows];print('median lift',round(float(np.median(l)),1),'min',round(min(l),1),'max',round(max(l),1))
