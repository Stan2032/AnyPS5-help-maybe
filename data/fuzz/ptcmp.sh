#!/bin/bash
# ptcmp.sh COUNT INPUTS SEEDS... : #28866's own check against the general one on the joined tree, all three generators, both wave sizes
export S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; export LD_LIBRARY_PATH=$S/ts/build/core/libs/libs/unpatched N=$1 K=$2; shift 2
for s in "$@"; do for w in 32 64; do for g in lw wf valid; do echo "$s $g $w"; done; done; done | nice xargs -P ${J:-3} -L 1 bash -c 'timeout 3000 python3 ptcmp.py $S/wl/t/plan.ts.head $S/wl/t/plan.ts.new $0 $N $1 $2 $K > $S/wl/pc.$1.$2.$0.txt 2>&1'
python3 - <<'PY'
import glob,ast,collections,re
c=collections.Counter(); n=l=u=bad=0
for f in glob.glob('/tmp/claude-0/s/148478877255/scratchpad/wl/pc.*.txt'):
    t=open(f).read(); l+=t.count('LOST '); u+=t.count('UNSOUND '); m=re.search(r'seed \d+: (\{.*\})\s*$',t)
    if not m: bad+=1; print('no result',f); continue
    for k,v in ast.literal_eval(m[1]).items(): c[k]+=v; n+=v
print(n,'programs; lost',l,'unsound',u,'runs without a result',bad)
for k,v in sorted(c.items()): print('  ',k,v)
PY
echo PTCMP DONE $(date -u +%H:%M)
