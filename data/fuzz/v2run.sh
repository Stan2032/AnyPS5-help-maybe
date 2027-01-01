#!/bin/bash
# v2run.sh LIB TAG : valid programs (place=before), all shapes, scrambled masks
S=/tmp/claude-0/s/148478877255/scratchpad; L=$1; T=$2; B=$S/ts/build/tests/agc_driver_fuzz_tables_tests; export LD_LIBRARY_PATH=$S/wl/$L; cd $S/wl
for w in 32 64; do for st in sc llvm; do echo "$w $st"; done; done | xargs -P 4 -L 1 bash -c 'timeout 1700 python3 '$S'/fz/llvmw.py '$B' '$T'b$1 '$S'/mesa/lvp32l.json $0 1 2 "{\"style\":\"$1\",\"place\":\"before\"}" > '$S'/wl/lw.'$T'.before.$0.$1.txt 2>&1'
for f in $S/wl/lw.$T.before.*.txt; do echo "$(basename $f): $(head -1 $f | cut -c1-200)"; done; echo "BEFORE DONE $(date -u +%H:%M)"
bash $S/fz/lwrun.sh $T 2 2 3 4 5; echo "SHAPES DONE $(date -u +%H:%M)"
bash $S/fz/scrun.sh $L $T 100 2 3 4 5 6 7 8 9; echo "ALL DONE $(date -u +%H:%M)"
