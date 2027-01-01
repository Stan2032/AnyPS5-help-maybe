#!/bin/bash
# random memory programs by kind; mmrun.sh SEED COUNT STEPS "wave kinds" ...
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; seed=$1 n=$2 k=$3; shift 3; export S seed n k
one(){ nice timeout 280 python3 memf.py $S/wmain/build/tests/agc_driver_fuzz_mem_tests ${ICD:-$S/mesa/lvp32l.json} $1 $seed $n $k $2 > mm/$1.$seed.$2.txt 2>&1 || echo "FAILED $*"; }
export -f one; printf '%s\n' "$@" | xargs -P ${P:-3} -L 1 bash -c 'one "$0" "$1"'
for x in "$@"; do set -- $x; echo "== $2"; cut -c1-360 mm/$1.$seed.$2.txt | head -${H:-9}; done
