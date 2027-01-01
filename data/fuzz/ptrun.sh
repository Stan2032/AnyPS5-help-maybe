#!/bin/bash
# ptrun.sh TAG TOOL COUNT INPUTS SEEDS... : plan verdict against the truth, both generators and the valid programs, both wave sizes
export S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; export LD_LIBRARY_PATH=$S/w28866/build/core/libs/libs/unpatched TOOL=$S/wl/t/$2 TAG=$1 N=$3 K=$4; shift 4
for s in "$@"; do for w in 32 64; do for g in lw wf valid; do echo "$s $g $w"; done; done; done | nice xargs -P ${J:-2} -L 1 bash -c 'timeout 1700 python3 plantruth.py $TOOL $0 $N $1 $2 $K > $S/wl/ptr.$TAG.$1.$2.$0.txt 2>&1'
cat $S/wl/ptr.$TAG.*.txt | grep -v UNSOUND | cut -c1-330; echo "unsound lines: $(cat $S/wl/ptr.$TAG.*.txt | grep -c UNSOUND)"
