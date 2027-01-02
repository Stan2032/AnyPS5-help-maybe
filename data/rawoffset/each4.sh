#!/bin/bash
# Evergate's final rule, one line per run, same 300 programs as each_p3_fix_*; then Registers' final code against today's main
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wl
until grep -q 'PAIR5 DONE' /tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/b27vd4pzo.output; do sleep 10; done
for s in 11 12 13 14 15; do while [ $(jobs -rp | wc -l) -ge 2 ]; do sleep 1; done; EACH=1 nice -n 8 python3 webfuzz.py $S/lc/p4_bin/agc_driver_fuzz_pointers_tests $S/mesa/lvp26.2.6.json $s 60 $S/wv/web_2f8c48f > each_web3_$s.txt 2>&1 & done; wait; echo "EACH3 DONE $(date -u +%H:%M)"
export RAW=1 TKINDS=V PRUN=$S/wl/fuzzud
MODES="none null unmapped range rubbish random dangling" STEPS=1,6 JOBS=2 bash pairr.sh reg_mainoff lw3 50 61 62 63
echo ---- longer; MODES=none STEPS=5,20 JOBS=2 bash pairr.sh reg_mainoff lw3 40 64 65
echo ---- 32 lanes; MODES=none WIDE=1 ICD=$S/mesa/lvp32l.json STEPS=1,6 JOBS=2 bash pairr.sh reg_mainoff lw3 40 66 67
echo "REG PAIRS DONE $(date -u +%H:%M)"
