#!/bin/bash
# lwrun.sh TAG PER SEEDS... : every shape and style, both wave sizes, 32-lane device
S=/tmp/claude-0/s/148478877255/scratchpad; TAG=$1; PER=$2; shift 2; B=${BIN:-$S/ts/build/tests/agc_driver_fuzz_tables_tests}
for s in "$@"; do for w in 32 64; do echo "$w $s"; done; done | xargs -P 4 -L 1 bash -c 'timeout 1700 python3 '$S'/fz/llvmw.py '$B' '$TAG' '$S'/mesa/lvp32l.json $0 $1 '$PER' > '$S'/wl/lw.'$TAG'.$0.$1.txt 2>&1'
for s in "$@"; do for w in 32 64; do head -1 $S/wl/lw.$TAG.$w.$s.txt; done; done
echo LWRUN DONE $(date -u +%H:%M)
