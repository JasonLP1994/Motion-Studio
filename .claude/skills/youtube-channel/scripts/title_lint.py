#!/usr/bin/env python3
"""Lint YouTube titles (and an optional thumbnail line) for Phillips English.
usage: title_lint.py --title "..." [--thumb "..."]  |  title_lint.py titles.txt [--thumb "..."]"""
import argparse, re, sys
HYPE = {'unlock','game-changer','gamechanger','dive','ultimate','secret','hack','insane','level'}
STOP = {'a','an','the','to','of','in','on','and','or','for','your','you','with','is','how','my','i'}
def words(s): return [w for w in re.findall(r"[a-z0-9'-]+", s.lower()) if w not in STOP]
def lint(t, thumb=None):
    n = len(t); score = 100; notes = []
    if n > 60: score -= min(40, (n-60)*2); notes.append(f'{n} chars: search cuts after 60 -> "{t[:57]}..."')
    elif n > 50: notes.append(f'{n} chars: fine on desktop, check the first 40 carry the subject')
    head = t[:40]
    if not re.search(r'\d|[A-Z][a-z]+ [A-Z]|"', head) and not any(k in head.lower() for k in ('how','why','stop','what')):
        score -= 8; notes.append('first 40 chars have no number, name, quote or question word')
    caps = [w for w in re.findall(r"\b[A-Z]{2,}\b", t) if w not in {'ED','TV','UK','US','IELTS','PE'}]
    if len(caps) > 2: score -= 10; notes.append(f'{len(caps)} ALL-CAPS words (max 2)')
    emo = len(re.findall(r'[\U0001F300-\U0001FAFF☀-➿]', t))
    if emo > 1: score -= 6; notes.append(f'{emo} emoji (max 1)')
    hy = [w for w in words(t) if w in HYPE]
    if hy: score -= 10; notes.append('hype words: ' + ', '.join(hy))
    if t.count('|') + t.count('(') > 1: score -= 5; notes.append('two add-ons ("|" and brackets): keep one')
    if thumb:
        tw = thumb.split()
        if len(tw) > 3: score -= 10; notes.append(f'thumbnail has {len(tw)} words (max 3)')
        ov = set(words(thumb)) & set(words(t))
        if ov and len(ov) >= max(1, len(set(words(thumb))) - 0): score -= 10; notes.append('thumbnail repeats the title: ' + ', '.join(sorted(ov)))
    return max(score, 0), notes
p = argparse.ArgumentParser(); p.add_argument('file', nargs='?'); p.add_argument('--title'); p.add_argument('--thumb')
a = p.parse_args()
ts = [a.title] if a.title else [l.strip() for l in open(a.file, encoding='utf-8') if l.strip()] if a.file else sys.exit(__doc__)
res = sorted(((lint(t, a.thumb), t) for t in ts), key=lambda r: -r[0][0])
for (s, notes), t in res:
    print(f'{s:3d}  [{len(t)}] {t}')
    for n in notes: print('      - ' + n)
    if not notes: print('      - ok')
