#!/bin/bash
# fpplan.sh: every module compiled by the plan tests, main against the fix (addresses fixed so both see the same input)
S=/tmp/claude-0/s/148478877255/scratchpad
for v in base fix; do rm -f $S/wv/fp_plan_$v.txt; (cd $S/wv/hash_$v && env LD_LIBRARY_PATH=$S/wv/hash_$v APS5_HASH_FILE=$S/wv/fp_plan_$v.txt ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg setarch -R timeout 900 ./agc_shader_memory_tests > $S/wv/fp_plan_$v.log 2>&1; echo "$v exit $? lines $(wc -l < $S/wv/fp_plan_$v.txt)"); done
