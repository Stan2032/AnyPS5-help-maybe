#!/bin/bash
# lwb.sh: the four sets hrun.sh lost to a quoting mistake: valid programs that load before the branch, both checks, one fingerprint file each
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; O=$S/wl/h; v=$1; w=$2; st=$3; rm -f $O/lwb$w-$st.$v.txt
LD_LIBRARY_PATH=$S/wl/$v APS5_HASH_FILE=$O/lwb$w-$st.$v.txt timeout 1500 setarch -R python3 llvmw.py $S/ts/build/tests/agc_driver_fuzz_tables_tests h$v$st $S/mesa/lvp32l.json $w 1 2 "{\"style\":\"$st\",\"place\":\"before\"}" > $O/lwb$w-$st.$v.log 2>&1; echo "lwb$w-$st $v rc=$? $(tail -1 $O/lwb$w-$st.$v.log | cut -c1-200)"
