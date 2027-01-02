#!/bin/bash
# pair.sh BASE CHANGE COUNT SEEDS... : every junk mode, same programs on both builds, one line per run
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wl; b=$1 c=$2 n=$3; shift 3
for m in ${MODES:-none null unmapped range rubbish float zero}; do for s in "$@"; do for v in $b $c; do
 while [ $(jobs -rp | wc -l) -ge ${JOBS:-3} ]; do sleep .3; done
 JUNK=${m#none} EACH=1 SHOW=0 TABLES=1 RUNNER=${PRUN:-$S/wl/fuzzjunk} nice -n 5 python3 webfuzz.py x ${ICD:-$S/mesa/lvp26.2.6.json} $s $n $S/wv/$v > pr/${v}_${m}_$s.txt 2>&1 &
done; done; done; wait
python3 pair.py $b $c "$@"
