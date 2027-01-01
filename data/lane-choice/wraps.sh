#!/bin/bash
# the strict build and the base on choices made inside an if, a loop, and after an if, with junk in the registers
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; B=$S/wmain/build/tests/agc_driver_fuzz_tables_tests; I=$S/mesa/lvp32l.json; O=$S/lc/w; mkdir -p $O
SH='"shapes":["uu","uuu","ifuu","ifuuz","uz","d0","u4","br","scs","rfl1","hzf","hzm"]'
one(){ LD_LIBRARY_PATH=$S/lc/$1 timeout 900 python3 pick2.py $B $I $2 $5 3 "{\"wrap\":\"$3\",\"junk\":\"$4\",$SH}" -m -j $O/$1.$2.$3.$4.$5.json > $O/$1.$2.$3.$4.$5.txt 2>&1 || echo "FAILED $*"; }
export -f one; export S B I O SH
for w in 32 64; do for r in if loop ifafter; do for j in alu load; do for v in strict base; do echo "$v $w $r $j $1"; done; done; done; done | xargs -P 2 -L 1 bash -c 'one "$0" "$1" "$2" "$3" "$4"'
echo "WRAPS DONE $(date -u +%H:%M)"
