#!/bin/bash
# after the Pointers build: a control library without the fix, the new tests on it, generated programs on both, then the full run
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wmain; B=$W/build; O=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/bhmw6162c.output
until grep -q '^build' $O; do sleep 15; done; grep -q '^build 0' $O || { echo "build failed"; tail -3 $O; exit 1; }
U=$B/core/libs/libs/unpatched; BASE=$(git -C $W merge-base upstream/main HEAD); echo "base $BASE"
nice ninja -C $B -j3 agc_driver_fuzz_pointers_tests > $S/wv/pt_fz.log 2>&1 || nice ninja -C $B -j3 tests/agc_driver_fuzz_pointers_tests > $S/wv/pt_fz.log 2>&1; echo "fuzz runner $?"
git -C $W checkout -q $BASE -- core/shader && nice ninja -C $B -j3 tests/agc_driver_descriptor_web_faults_tests > $S/wv/pt_ctl.log 2>&1; echo "control build $?"
mkdir -p $S/wv/p3_main; cp $U/libSceAgcDriver.prx $U/libc.prx $U/libkernel.prx $S/wv/p3_main/
git -C $W checkout -q HEAD -- core/shader && nice ninja -C $B -j3 tests/agc_driver_descriptor_web_faults_tests > $S/wv/pt_res.log 2>&1; echo "restore build $? dirty: $(git -C $W status --short --ignore-submodules | grep -vc '^??')"
md5sum $S/wv/p3_*/libSceAgcDriver.prx $U/libSceAgcDriver.prx | cut -c1-12 | tr '\n' ' '; echo
for v in p3_main p3_fix; do env LD_LIBRARY_PATH=$S/wv/$v GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json timeout 300 $B/tests/agc_driver_descriptor_web_faults_tests > $S/wv/pt_arm_$v.log 2>&1; echo "$v: exit $? $(tail -1 $S/wv/pt_arm_$v.log | cut -c1-220)"; done
for v in p3_main p3_fix; do bash $S/pf/many.sh ${v}s $S/mesa/lvp26.2.6.json $S/wv/$v 300 11 12 13; PAD=1 bash $S/pf/many.sh ${v}p $S/mesa/lvp26.2.6.json $S/wv/$v 200 21 22 23 41 42 43; done
python3 $S/pf/sum.py p3_mains p3_fixs p3_mainp p3_fixp; echo "GENERATED DONE $(date -u +%H:%M)"
bash $S/wv/full.sh $W $S/mesa/lvp26.2.6.json full_pt_2626
