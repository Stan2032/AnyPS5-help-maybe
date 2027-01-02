#!/bin/bash
# build one driver per mutated tracker, then put the real one back
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wmain; F=$W/core/shader/recompiler/Optimization/src/ResourceTracker.cpp
for v in noref noslot alldom noguard nomark stale v3; do cp $S/wv/RT.$v.cpp $F; ninja -C $W/build -j4 core/libs/libs/unpatched/libSceAgcDriver.prx > $S/wv/mut_$v.log 2>&1; r=$?; mkdir -p $S/wv/lib_$v; cp $W/build/core/libs/libs/unpatched/libSceAgcDriver.prx $S/wv/lib_$v/; for l in libc.prx libkernel.prx; do ln -sf $(readlink -f $S/wv/lib_mut0/$l) $S/wv/lib_$v/$l; done; echo "$v rc $r $(date -u +%H:%M)"; done
cmp $F $S/wv/RT.v3.cpp && echo "real one is back"
