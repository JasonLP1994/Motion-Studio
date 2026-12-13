#!/usr/bin/env python3
"""Measured two-pass voice chain (ffmpeg only).
usage: voice_chain.py in.(wav|mp4) out.wav [--target -14] [--mono]
1. measure loudness, speech RMS and room floor; 2. high-pass 80 Hz, optional afftdn, 3:1 compressor at
speech RMS + 9 dB, optional de-esser, limiter; 3. linear two-pass loudnorm to the target. Prints a report."""
import argparse, json, subprocess, sys, numpy as np

def run(a): return subprocess.run(a, capture_output=True, text=True)
def pcm(path, sr=16000):
    r = subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(sr),'-f','f32le','-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)
def loud(path, af=''):
    r = run(['ffmpeg','-hide_banner','-i',path,'-af',(af+',' if af else '')+'loudnorm=print_format=json','-f','null','-']).stderr
    return json.loads(r[r.rindex('{'):])

p = argparse.ArgumentParser(); p.add_argument('inp'); p.add_argument('out'); p.add_argument('--target', type=float, default=-14.0); p.add_argument('--mono', action='store_true')
a = p.parse_args()
x = pcm(a.inp); w = 800; n = len(x)//w
if n < 20: sys.exit('input too short')
db = 20*np.log10(np.sqrt((x[:n*w].reshape(n, w)**2).mean(1))+1e-9)
floor = float(np.percentile(db, 10)); speech = float(np.percentile(db[db > floor+15], 50)) if (db > floor+15).any() else float(np.percentile(db, 70))
X = np.abs(np.fft.rfft(x[:min(len(x), 16000*60)])); f = np.fft.rfftfreq(min(len(x), 16000*60), 1/16000)
body = X[(f > 1000) & (f < 3000)].mean(); sib = X[(f > 6000) & (f < 7900)].mean()
sib_excess = 20*np.log10(sib/body+1e-9)
L0 = loud(a.inp); pre = max(0.0, -20.0-float(L0['input_i'])) if float(L0['input_i']) < -26 else 0.0
chain = []
if pre: chain.append(f'volume={pre:.1f}dB')
chain.append('highpass=f=80')
if floor > -60: chain.append(f'afftdn=nr={min(12, max(6, (floor+60)/2+6)):.0f}:nf={max(-80, floor):.0f}')
thr = min(-12.0, speech+pre+9.0)
chain.append(f'acompressor=ratio=3:threshold={thr:.1f}dB:attack=8:release=150:knee=2.5')
if sib_excess > -6: chain.append('deesser=i=0.4:m=0.5:f=0.5')
chain.append('alimiter=limit=0.79:attack=5:release=100:level=false')
af = ','.join(chain)
L = loud(a.inp, af)
norm = (f"loudnorm=I={a.target}:TP=-1.5:LRA=11:measured_I={L['input_i']}:measured_TP={L['input_tp']}:"
        f"measured_LRA={L['input_lra']}:measured_thresh={L['input_thresh']}:offset={L['target_offset']}:linear=true")
subprocess.run(['ffmpeg','-v','error','-y','-i',a.inp,'-af',af+','+norm+',aresample=48000','-ac','1' if a.mono else '2','-ar','48000',a.out], check=True)
Lf = loud(a.out)
print(json.dumps({'room_floor_db': round(floor,1), 'speech_rms_db': round(speech,1), 'sibilance_excess_db': round(float(sib_excess),1),
  'pre_gain_db': round(pre,1), 'chain': af, 'out_lufs': Lf['input_i'], 'out_tp': Lf['input_tp']}, indent=1))
