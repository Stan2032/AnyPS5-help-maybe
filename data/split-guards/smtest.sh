#!/bin/bash
# smtest.sh: the program-level capture test with the fix, then with main's recompiler
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wbase; F=$W/core/shader/recompiler/Optimization/src/SrtWalker/SrtDescriptorEvaluation.cpp
run(){ nice ninja -C $W/build -j3 tests/agc_shader_memory_tests core/libs/libs/unpatched/libSceAgcDriver.prx > $S/wv/sm_$1.log 2>&1 || { echo "$1 build failed"; grep -m3 'error:' $S/wv/sm_$1.log; return; }
mkdir -p $S/wv/sm_$1; cp $W/build/tests/agc_shader_memory_tests $W/build/core/libs/libs/unpatched/libSceAgcDriver.prx $S/wv/sm_$1/; for l in libc.prx libkernel.prx; do cp $(readlink -f $W/build/core/libs/libs/unpatched/$l) $S/wv/sm_$1/$l; done
(cd $S/wv/sm_$1; LD_LIBRARY_PATH=$S/wv/sm_$1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg timeout 100 ./agc_shader_memory_tests > run.log 2>&1; echo "$1: exit $? $(date -u +%H:%M) $(grep -aE 'skipped sources|exception|EXCEPTION|failed' run.log | head -2 | cut -c1-260)"); }
run fix
sed -i 's/if (!skipped(read.read) \&\& /if (/' $F; run main; cp $S/wv/SDE.fix.cpp $F
git -C $W diff --stat | tail -1; echo SM DONE
