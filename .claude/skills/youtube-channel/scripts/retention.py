#!/usr/bin/env python3
"""Read a YouTube Studio audience-retention CSV: hook leak, cliffs, slide.
usage: retention.py retention.csv [--duration SECONDS] [--transcript words.json|.srt]
CSV: a position column (ratio 0-1, percent or seconds) and a retention column (ratio or percent)."""
import argparse, csv, json, re, sys
p = argparse.ArgumentParser(); p.add_argument('csv'); p.add_argument('--duration', type=float); p.add_argument('--transcript')
a = p.parse_args()
rows = list(csv.reader(open(a.csv, encoding='utf-8-sig')))
num = lambda v: float(re.sub(r'[^0-9.\-]', '', v)) if re.search(r'\d', v or '') else None
data = [(num(r[0]), num(r[1])) for r in rows if len(r) >= 2 and num(r[0]) is not None and num(r[1]) is not None]
if len(data) < 5: sys.exit('could not read position/retention columns')
xs, ys = zip(*data)
if max(ys) > 2: ys = [y/100 for y in ys]
if max(xs) <= 1.0001: xs = [x*(a.duration or 100) for x in xs]; unit = 's' if a.duration else '%'
elif max(xs) <= 100.0001 and a.duration: xs = [x/100*a.duration for x in xs]; unit = 's'
else: unit = 's'
def at(t):
    for x, y in zip(xs, ys):
        if x >= t: return y
    return ys[-1]
words = []
if a.transcript:
    t = open(a.transcript, encoding='utf-8').read()
    if a.transcript.endswith('.json'):
        j = json.loads(t); words = [(w['s'], w['w']) for w in (j['words'] if isinstance(j, dict) else j)]
    else:
        for m in re.finditer(r'(\d+):(\d+):(\d+)[,.](\d+) -->.*\n(.+)', t):
            words.append((int(m[1])*3600+int(m[2])*60+int(m[3])+int(m[4])/1000, m[5]))
def said(t): return ' '.join(w for s, w in words if t-4 <= s <= t+3)[:120]
fmt = lambda t: f'{int(t//60)}:{int(t%60):02d}' if unit == 's' else f'{t:.0f}%'
start = ys[0]; h = start - at(30 if unit == 's' else 30/(a.duration or 100)*100 if a.duration else 5)
print(f'HOOK LEAK: lost {h*100:.0f} points in the first 30s ({"healthy" if h < .25 else "fix the first 15s of the script"})')
drops = sorted(((ys[i-1]-ys[i], xs[i]) for i in range(1, len(ys)) if xs[i] > (30 if unit=='s' else 5)), reverse=True)[:3]
for d, t in drops:
    if d > 0.015: print(f'CLIFF at {fmt(t)}: -{d*100:.1f} pts' + (f'  | "{said(t)}"' if words else ''))
mid = [y for x, y in zip(xs, ys) if (xs[-1]*.25) <= x <= (xs[-1]*.85)]
if len(mid) > 2: print(f'SLIDE: {(mid[0]-mid[-1])*100:.0f} pts lost across the middle ({"flat: fine" if mid[0]-mid[-1] < .15 else "steady bleed: tighten pacing"})')
print(f'END: {ys[-1]*100:.0f}% still watching')
