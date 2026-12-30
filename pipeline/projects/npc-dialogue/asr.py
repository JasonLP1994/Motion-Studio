import sys,subprocess,numpy as np,re,difflib
sys.path.insert(0,'.')
from data import *
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','a/yt_n.wav','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
i=int(sys.argv[1]);a,b=(0,x.size//2) if i==0 else (x.size//2,x.size);o=D['hook']['n']/30;H=[]
for q in m.transcribe(x[a:b],beam_size=1,word_timestamps=True)[0]:H+= [(nz(w.word),w.start+a/16000) for w in q.words]
R_=[(nz(w['w']),w['s']+(o if W is WM else 0)) for W in(WH,WM) for w in W];R_=[r for r in R_ if a/16000<=r[1]<b/16000]
for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,[r[0] for r in R_],[h[0] for h in H],autojunk=False).get_opcodes():
    if t!='equal':print(t,round((R_[i1:i1+1] or [(0,0)])[0][1],1),[r[0] for r in R_[i1:i2]],'->',[h[0] for h in H[j1:j2]])
