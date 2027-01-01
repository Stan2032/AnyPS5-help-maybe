#!/bin/bash
# scrun.sh LIB TAG COUNT SEEDS... : scrambled programs from both generators, both wave sizes, 32-lane device, with a chosen driver library
S=/tmp/claude-0/s/148478877255/scratchpad; export LD_LIBRARY_PATH=$S/wl/$1; TAG=$2; N=$3; shift 3; B=$S/ts/build/tests/agc_driver_fuzz_tables_tests
for s in "$@"; do for w in 32 64; do for g in lw wf; do echo "$w $s $g"; done; done; done | xargs -P 4 -L 1 bash -c 'timeout 1700 python3 '$S'/fz/scramble.py '$B' '$TAG' '$S'/mesa/lvp32l.json $0 $1 '$N' $2 > '$S'/wl/scr.'$TAG'.$0.$1.$2.txt 2>&1'
for s in "$@"; do for w in 32 64; do for g in lw wf; do cut -c1-330 $S/wl/scr.$TAG.$w.$s.$g.txt; done; done; done; echo SCRUN DONE $(date -u +%H:%M)
