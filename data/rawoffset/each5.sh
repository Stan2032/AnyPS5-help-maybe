#!/bin/bash
# Registers, all pairs again after the s2/s3 collision in the tester was fixed: main -> lw3, and lw3 -> rp1 (with Pointers)
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wl; export RAW=1 TKINDS=V PRUN=$S/wl/fuzzud JOBS=${JOBS:-2}
echo "---- short, main to fix"; MODES="none null unmapped range rubbish random dangling" STEPS=1,6 bash pairr.sh reg_mainoff lw3 50 61 62 63
for v in reg_mainoff lw3; do for s in 61 62 63; do cp pr/${v}_none_$s.txt pr/keep5_${v}_$s.txt; done; done
echo "---- longer, main to fix"; MODES=none STEPS=6,20 bash pairr.sh reg_mainoff lw3 40 64 65
for v in reg_mainoff lw3; do for s in 64 65; do cp pr/${v}_none_$s.txt pr/keep5_${v}_$s.txt; done; done
echo "---- fix to fix with Pointers"; MODES="none null dangling" STEPS=1,6 bash pairr.sh lw3 rp1 50 61 62 63
MODES=none STEPS=6,20 bash pairr.sh lw3 rp1 40 64 65
echo "EACH5 DONE $(date -u +%H:%M)"
