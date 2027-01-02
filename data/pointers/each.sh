#!/bin/bash
# the same runs on main and on the fix, one line per run, to pair them
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/pf
go(){ EACH=1 SHOW=0 nice -n 8 python3 ptrfuzz.py $S/lc/p4_bin/agc_driver_fuzz_pointers_tests $S/mesa/lvp26.2.6.json $2 300 $S/wv/$1 > each_$1_$2.txt 2>&1; }
for s in 11 12 13; do go p3_main $s & go p3_fix $s & wait; done
python3 - <<'PY'
import collections
C=collections.Counter(); n=0
for s in (11,12,13):
    R=[{tuple(l.split('|')[1:3]):l.rstrip().split('|')[3:] for l in open(f'each_{v}_{s}.txt') if l.startswith('EACH')} for v in ('p3_main','p3_fix')]
    assert R[0].keys()==R[1].keys(); n+=len(R[0])
    for k in R[0]: C[(R[0][k][0],R[0][k][1],R[1][k][1])]+=1
print('paired runs',n)
for k,v in sorted(C.items()): print(f'{v:7d}  {k[0]:18s} main {k[1]:16s} fix {k[2]}')
PY
echo "EACH DONE $(date -u +%H:%M)"
