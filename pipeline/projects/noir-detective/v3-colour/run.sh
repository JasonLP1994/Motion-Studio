cd /tmp/claude-0/s/749570254930/scratchpad/v18; mkdir -p r
while ! grep -q DONE base.log || [ $(cat r?.log | grep -c ^done) -lt 4 ]; do sleep 2; done
python3 - > jobs <<'P'
E=[0,618]+list(range(1400,11497,780));E=[e for e in E if e<11497-300]+[11497]
assert 8950 not in E
for k,(a,b) in enumerate(zip(E,E[1:])): print(a,b,f'r/p{k:02d}.mp4')
P
xargs -P3 -L1 python3 final.py < jobs; echo ALLDONE
