#!/usr/bin/env python3
"""Check a YouTube chapter list will render. Lines like "0:00 Intro" or "1:02:03 Title".
usage: chapters_check.py chapters.txt [--duration SECONDS]   (or pipe the list on stdin)"""
import argparse, re, sys
p = argparse.ArgumentParser(); p.add_argument('file', nargs='?'); p.add_argument('--duration', type=float)
a = p.parse_args()
lines = (open(a.file, encoding='utf-8') if a.file else sys.stdin).read().splitlines()
ch = []
for l in lines:
    m = re.match(r'\s*((?:\d+:)?\d{1,2}:\d{2})\s+(.+)', l)
    if m:
        parts = [int(x) for x in m.group(1).split(':')]; s = 0
        for x in parts: s = s*60 + x
        ch.append((s, m.group(2).strip(), m.group(1)))
err = []
if not ch: sys.exit('no chapter lines found')
if ch[0][0] != 0: err.append(f'first chapter is {ch[0][2]}, must be 0:00')
if len(ch) < 3: err.append(f'only {len(ch)} chapters, need at least 3')
ends = [c[0] for c in ch[1:]] + ([a.duration] if a.duration else [])
for i, (s, t, raw) in enumerate(ch):
    if i < len(ends) and ends[i] - s < 10: err.append(f'"{raw} {t}" lasts {ends[i]-s:.0f}s, needs 10s')
    if i and s <= ch[i-1][0]: err.append(f'"{raw}" is not after the previous chapter')
    if len(t.split()) > 6: err.append(f'"{t}" is long: name the promise in 3-5 words')
if not a.duration: print('(no --duration: last chapter length not checked)')
print('\n'.join(f'{c[2]} {c[1]}' for c in ch))
print('\nVALID: will render as chapters' if not err else '\nINVALID:\n  - ' + '\n  - '.join(err))
sys.exit(1 if err else 0)
