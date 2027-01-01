#!/bin/bash
# the same memory programs on a renderer that runs 8 lanes at a time
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; export GALLIUM_OVERRIDE_CPU_CAPS=avx LPW=256
for s in ${SEEDS:-3 4}; do for w in 32 64; do for k in lds,alu raw,str,alu lds,raw,str,alu; do echo "$s $w $k"; done; done; done | nice -n 15 xargs -P 2 -L 1 bash -c 'timeout 300 python3 memf.py '$S'/wmain/build/tests/agc_driver_fuzz_mem_tests '$S'/mesa/lvp26.2.6.json $1 $0 12 12 $2 > mm/n8.$0.$1.$2.txt 2>&1 || echo "FAILED $0 $1 $2"'
head -qn 5 mm/n8.*.txt | cut -c1-420
