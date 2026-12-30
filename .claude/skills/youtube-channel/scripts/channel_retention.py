#!/usr/bin/env python3
"""Compare retention across several videos and find the pattern.
usage: channel_retention.py "Title=file.csv@SECONDS" ["Title=file.csv@SECONDS" ...]   (SECONDS = video length)"""
import csv, re, sys
num = lambda v: float(re.sub(r'[^0-9.\-]', '', v)) if re.search(r'\d', v or '') else None
def load(path, dur):
    d = [(num(r[0]), num(r[1])) for r in csv.reader(open(path, encoding='utf-8-sig')) if len(r) >= 2]
    d = sorted((x, y) for x, y in d if x is not None and y is not None)
    if len(d) < 5: sys.exit(f'{path}: could not read position/retention columns')
    top = max(x for x, _ in d); k = dur if top <= 1.0001 else dur/100 if top <= 100.0001 else 1
    s = 100 if max(y for _, y in d) <= 2 else 1
    return [(x*k, y*s) for x, y in d]
def at(d, t):
    for (x0, y0), (x1, y1) in zip(d, d[1:]):
        if x0 <= t <= x1: return y0 + (y1-y0)*(t-x0)/((x1-x0) or 1)
    return d[-1][1]
f = lambda t: f'{int(t//60)}:{int(t%60):02d}'
if len(sys.argv) < 2: sys.exit(__doc__)
rows = []
for a in sys.argv[1:]:
    m = re.fullmatch(r'(.+?)=(.+)@([\d.]+)', a)
    if not m: sys.exit(f'bad argument: {a}\n{__doc__}')
    dur = float(m[3]); d = load(m[2], dur); step = max(10, dur*.04)
    cand = sorted(((at(d, t)-at(d, t+step), t) for t in [30+i*step/2 for i in range(int(max(0, dur*.93-30-step)/(step/2))+1)]), reverse=True)
    rows.append((m[1], dur, d[0][1]-at(d, 30), at(d, dur/2), at(d, dur*.95), *(cand[0] if cand else (0, 0)), step))
print(f'{"video":32} length  lost by 0:30  left at half  left near end  steepest drop')
for t, dur, h, mid, end, drop, w, step in rows:
    print(f'{t[:32]:32} {f(dur):>6} {h:>9.0f} pts {mid:>11.0f}% {end:>13.0f}%  -{drop:.0f} pts at {f(w)}-{f(w+step)}')
n = len(rows); leak = sum(r[2] > 25 for r in rows); half = sum(r[3] < 40 for r in rows)
print(f'\nLost more than 25 pts by 0:30: {leak} of {n} videos | under 40% left at halfway: {half} of {n}')
if n < 4: print('Fewer than 4 videos: treat any pattern as a hint, not a finding.')
