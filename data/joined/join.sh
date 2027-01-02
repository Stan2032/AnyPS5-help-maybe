#!/bin/bash
# join.sh LIBNAME : the random programs of Evergate (A), Computed (B) and Branches (C) on the joined driver, compared run by run with each single fix
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wl; v=$1; I=$S/mesa/lvp26.2.6.json; mkdir -p jn
w(){ while [ $(jobs -rp | wc -l) -ge ${JOBS:-2} ]; do sleep .3; done; }
for s in 11 12 13 14 15; do w; EACH=1 SHOW=0 nice -n 10 python3 webfuzz.py $S/wl/fuzzweb $I $s 60 $S/wv/$v > jn/${v}_A_$s.txt 2>&1 & done
for s in 41 42 44; do w; STEPS=1,5 EACH=1 SHOW=0 TABLES=1 RUNNER=$S/wl/fuzzjunk nice -n 10 python3 webfuzz.py x $I $s 40 $S/wv/$v > jn/${v}_B_$s.txt 2>&1 & done
for s in 45 46; do w; STEPS=4,18 EACH=1 SHOW=0 TABLES=1 RUNNER=$S/wl/fuzzjunk nice -n 10 python3 webfuzz.py x $I $s 40 $S/wv/$v > jn/${v}_B_$s.txt 2>&1 & done
for s in 61 62 63; do w; RAW=1 TKINDS=V STEPS=1,6 EACH=1 SHOW=0 TABLES=1 RUNNER=$S/wl/fuzzud nice -n 10 python3 webfuzz.py x $I $s 50 $S/wv/$v > jn/${v}_C_$s.txt 2>&1 & done
for s in 64 65; do w; RAW=1 TKINDS=V STEPS=6,20 EACH=1 SHOW=0 TABLES=1 RUNNER=$S/wl/fuzzud nice -n 10 python3 webfuzz.py x $I $s 40 $S/wv/$v > jn/${v}_C_$s.txt 2>&1 & done
wait; python3 join.py $v; echo "JOIN DONE $(date -u +%H:%M)"
