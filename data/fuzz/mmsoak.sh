#!/bin/bash
# many random memory programs, low priority; any "wrong", "stop" or unexplained refusal is a finding
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz
for s in $(seq ${FROM:-100} ${TO:-111}); do for w in 32 64; do for k in lds,alu raw,str,alu lds,raw,str,alu; do echo "$s $w $k"; done; done; done | nice -n 19 xargs -P ${P:-1} -L 1 bash -c 'timeout 400 python3 memf.py '$S'/wmain/build/tests/agc_driver_fuzz_mem_tests '${ICD:-$S/mesa/lvp32l.json}' $1 $0 12 14 $2 > mm/s$0.$1.$2.txt 2>&1 || echo "FAILED $0 $1 $2"'
grep -hE '^wave' mm/s*.txt | grep -oE "'(ok|wrong|refused|stop)': [0-9]+" | awk -F"[':]+" '{c[$2]+=$3} END{for(k in c) print k, c[k]}'; echo "MMSOAK DONE $(date -u +%H:%M)"
