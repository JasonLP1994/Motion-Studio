import json,wave,numpy as np,subprocess,sys
T=json.load(open('tt.json'));FM=json.load(open('final_map.json'));H=FM['H'];HL=FM['HL']
rd=lambda f:np.frombuffer(wave.open(f).readframes(10**9),np.int16).astype(np.float32)
mix=rd('mix.wav');nv=rd('nonvoice.wav')
def mp(f): return f+sum(HL for h in H if h<=f)
for c in T:
    a,b=mp(c['a']),mp(c['b']);x=mix[a*1600:b*1600].copy();t=nv[b*1600:b*1600+45*1600].copy()
    t*=np.linspace(1,0,len(t));f=int(0.1*48000);x[:f]*=np.linspace(0,1,f)
    y=np.concatenate([x,t]).clip(-32768,32767).astype(np.int16)
    o=wave.open(f"tt/a{c['k']}.wav",'wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(48000);o.writeframes(y.tobytes());o.close()
    subprocess.run(['python3','/tmp/claude-0/s/749570254930/scratchpad/norm.py',f"tt/a{c['k']}.wav",f"tt/n{c['k']}.wav",'-14'],check=True)
    print(c['k'],len(y)/48000)
