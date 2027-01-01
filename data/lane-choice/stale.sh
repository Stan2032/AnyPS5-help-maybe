#!/bin/bash
# reads of lanes that hold an older value: the fix, and main's recompiler, on the same programs
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; export S B=$S/wmain/build/tests/agc_driver_fuzz_tables_tests I=$S/mesa/lvp32l.json
one(){ LD_LIBRARY_PATH=$S/lc/$1 nice timeout 300 python3 pick2.py $B $I $2 $3 5 "{\"wrap\":\"$4\",\"shapes\":[\"rl\",\"rls\",\"rlj\",\"rlt\",\"rfs\",\"rfj\",\"rft\"]}" -j $S/lc/st/$1.$2.$3.$4.json > $S/lc/st/$1.$2.$3.$4.txt 2>&1 || echo "FAILED $*"; }
export -f one
for x in ${SEEDS:-32}; do for w in 32 64; do for r in none if loop; do for v in strict base; do echo "$v $w $x $r"; done; done; done; done | xargs -P 3 -L 1 bash -c 'one "$0" "$1" "$2" "$3"'
python3 - <<'PY'
import glob,json,collections
T=collections.Counter()
for f in glob.glob('/tmp/claude-0/s/148478877255/scratchpad/lc/st/*.json'):
    v=f.split('/')[-1].split('.')[0]
    for src,sh,x,_ in json.load(open(f)): T[(v,src,{True:'lane chose',False:'lane kept the older value',None:'active lane'}[sh.get('took')],x[0])]+=1
for k,n in sorted(T.items()): print(n,*k,sep=' | ')
PY
