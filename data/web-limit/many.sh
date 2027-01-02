#!/bin/bash
# many.sh TAG ICD LIBDIR COUNT SEED...: one process per seed, at most 2 at a time
S=/tmp/claude-0/s/148478877255/scratchpad; tag=$1 icd=$2 lib=$3 n=$4; shift 4
for s in "$@"; do while [ $(jobs -rp | wc -l) -ge ${JOBS:-2} ]; do sleep 1; done; nice -n 8 python3 $S/wl/webfuzz.py $S/lc/p4_bin/agc_driver_fuzz_pointers_tests $icd $s $n $lib > $S/wl/m_${tag}_$s.txt 2>&1 & done; wait; echo "web $tag done $(date -u +%H:%M)"
