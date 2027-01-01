#!/bin/bash
# three builds x two wave sizes x three register states, same programs for each build
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; B=$S/wmain/build/tests/agc_driver_fuzz_tables_tests; I=$S/mesa/lvp32l.json; O=$S/lc/m; mkdir -p $O
SH='"shapes":["uu","uuu","ifuu","ifuuz","vu","vv","ifvu","kk","v","uz","zu","d0","u4","br","scs","sc64","rl","rfl1","hzf","hzl","hzm"]'
one(){ LD_LIBRARY_PATH=$S/lc/$1 timeout 900 python3 pick2.py $B $I $2 $4 3 "{\"junk\":\"$3\",$SH}" -m -j $O/$1.$2.$3.$4.json > $O/$1.$2.$3.$4.txt 2>&1 || echo "FAILED $1 $2 $3 $4"; }
for j in none alu load; do for w in 32 64; do for v in base fold strict; do echo "$v $w $j $1"; done; done; done | xargs -P 2 -L 1 bash -c 'true' ; 
export -f one; export S B I O SH
for j in none alu load; do for w in 32 64; do for v in base fold strict; do echo "$v $w $j $1"; done; done; done | xargs -P 2 -L 1 bash -c 'one "$0" "$1" "$2" "$3"'
echo "MATRIX DONE $(date -u +%H:%M)"
