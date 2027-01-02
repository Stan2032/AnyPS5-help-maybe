#!/bin/bash
# many.sh TAG ICD LIBDIR|- COUNT SEED...: one process per seed, at most 3 at a time
S=/tmp/claude-0/s/148478877255/scratchpad; B=$S/wmain/build/tests/agc_driver_fuzz_pointers_tests; tag=$1 icd=$2 lib=$3 n=$4; shift 4
for s in "$@"; do while [ $(jobs -rp | wc -l) -ge 3 ]; do sleep 1; done; nice -n 5 python3 $S/pf/ptrfuzz.py $B $icd $s $n $lib > $S/pf/m_${tag}_$s.txt 2>&1 & done; wait; echo "many $tag done $(date -u +%H:%M)" >> $S/pf/many.log
