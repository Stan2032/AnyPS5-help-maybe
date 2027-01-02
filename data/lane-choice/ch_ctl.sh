#!/bin/bash
# Choice: keep the fixed library, build main + 34602 without the fix, show that the new tests fail on it, restore
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/ts; B=$W/build; BASE=bb51420cbc4; U=$B/core/libs/libs/unpatched
T="tests/agc_driver_descriptor_web_faults_tests tests/agc_driver_waterfall_images_tests agc_shader_memory_tests"
keep(){ mkdir -p $S/lc/$1; cp $U/libSceAgcDriver.prx $U/libc.prx $U/libkernel.prx $S/lc/$1/; echo "$1 $(md5sum $S/lc/$1/libSceAgcDriver.prx | cut -c1-12)"; }
arm(){ for i in 26.2.6 32l; do for t in agc_driver_descriptor_web_faults_tests agc_driver_waterfall_images_tests agc_shader_memory_tests; do
 if [ $i = 32l ]; then E="LP_NATIVE_VECTOR_WIDTH=1024 VK_ICD_FILENAMES=$S/mesa/lvp32l.json"; else E="GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json"; fi
 [ $t = agc_shader_memory_tests ] && [ $i = 32l ] && continue
 X=$(find $B -name $t -type f -perm -u+x | head -1); env $E MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg timeout 300 $X > $S/wv/ch_arm_$1.$i.$t.log 2>&1; echo "$1 $i $t exit $? | $(grep -vE '^\[' $S/wv/ch_arm_$1.$i.$t.log | tail -1 | cut -c1-230)"; done; done; }
keep p4_fix; arm fix
git -C $W checkout -q $BASE -- core/shader && nice -n 15 ninja -C $B -j2 $T > $S/wv/ch_ctl.log 2>&1; echo "control build $? $(date -u +%H:%M)"; keep p4_base; arm base
git -C $W checkout -q HEAD -- core/shader && nice -n 15 ninja -C $B -j2 $T > $S/wv/ch_res.log 2>&1; echo "restore $? dirty $(git -C $W status --short --ignore-submodules | grep -vc '^??') $(md5sum $U/libSceAgcDriver.prx | cut -c1-12)"
echo "CHOICE CONTROL DONE $(date -u +%H:%M)"
