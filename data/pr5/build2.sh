#!/bin/bash
# harness for PR 5 and for main, from the warm ts tree
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts || exit 1; export WORK=$S/bench/work REPO=$S/ts BUILD=$S/ts/build JOBS=3; T=$S/bench/bench/compute-shader-cost; D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
for v in pr5:local/pr5-on-main main:upstream/main; do git checkout -q --detach ${v#*:} || exit 1; cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > $S/bench/cm.log 2>&1
bash $T/build_harness.sh ${v%%:*} > $S/bench/b_${v%%:*}.log 2>&1 || { echo "STOP build ${v%%:*}"; grep -m5 -E 'error|unknown target' $S/bench/b_${v%%:*}.log; exit 1; }; tail -1 $S/bench/b_${v%%:*}.log; done
cmake -S . -B build > $S/bench/cm.log 2>&1; git status --short --ignore-submodules | grep -v '^??'; cmp $WORK/pr5/libSceAgcDriver.prx $WORK/main/libSceAgcDriver.prx > /dev/null && echo "SAME BINARY" ; echo HARNESS DONE
