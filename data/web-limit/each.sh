#!/bin/bash
# the same web programs on the driver without and with the change, one line per run
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wl
go(){ EACH=1 SHOW=0 nice -n 8 python3 webfuzz.py $S/lc/p4_bin/agc_driver_fuzz_pointers_tests $S/mesa/lvp26.2.6.json $2 60 $S/wv/$1 > each_$1_$2.txt 2>&1; }
for s in 11 12 13 14 15; do go p3_fix $s & go web_fix $s & wait; done
python3 - <<'PY'
import collections
C=collections.Counter(); same=diff=0
for s in (11,12,13,14,15):
    R=[{tuple(l.split('|')[1:3]):l.rstrip().split('|')[3:] for l in open(f'each_{v}_{s}.txt') if l.startswith('EACH')} for v in ('p3_fix','web_fix')]
    assert R[0].keys()==R[1].keys()
    for k in R[0]:
        b,f=R[0][k],R[1][k]; C[(b[0],b[1],f[1])]+=1
        if b[1]!='refused': same+=b==f; diff+=b!=f
print('accepted before: same result',same,'different',diff)
for k,v in sorted(C.items()): print(f'{v:6d}  {k[0]:10s} before {k[1]:26s} with the change {k[2]}')
PY
python3 - <<'PY'
import sys,collections; sys.argv=['x']; sys.path.insert(0,'.')
import webfuzz as w
def walk(b,out):
    for n in b:
        if n[0] in ('L','S','J'): out.append(n)
        elif n[0]=='IF': walk(n[2],out); walk(n[3],out)
        elif n[0]=='LOOP': walk(n[2],out)
    return out
C=collections.defaultdict(collections.Counter)
for s in (11,12,13,14,15):
    ref={int(l.split('|')[1]) for l in open(f'each_web_fix_{s}.txt') if l.startswith('EACH') and '|refused|' in l}; old={int(l.split('|')[1]) for l in open(f'each_p3_fix_{s}.txt') if l.startswith('EACH') and '|refused|' in l}
    for i in old:
        b,l,r=w.build(s,i); g=walk(b,[]); im={n[1] for n in g if n[0]=='L' and n[3]==8}; sa={n[1] for n in g if n[0]=='S' and n[3]==4}; top=[n for n in b if n[0]=='S']
        pi=any(n[0]=='L' and n[3]!=8 for n in g); ps=any(n[0]=='S' and n[3]!=4 for n in g)
        key=(f'whole T# {"1" if len(im)<2 else "2+"}',f'whole S# beside the first {min(len(sa),2)}', 'S# parts' if ps else '-', 'junk' if any(n[0]=='J' for n in g) else '-')
        C[key]['refused' if i in ref else 'now works']+=1
for k,v in sorted(C.items()): print(k,dict(v))
PY
echo "WEB EACH DONE $(date -u +%H:%M)"
