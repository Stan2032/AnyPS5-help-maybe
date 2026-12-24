#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
export ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
N='agc_driver_partial_wave_lane_read agc_driver_read_lane_stale_loop_value agc_driver_select_distinct_definitions agc_driver_storage_eviction_guest_writes agc_driver_image_resinfo_dimension'
R="^($(echo $N | tr ' ' '|'))\$"
t(){ nice ninja -C build $(for n in $N; do echo tests/${n}_tests; done) > $S/ac_$1.log 2>&1 || { echo "$1 BUILD FAIL"; grep -m3 error: $S/ac_$1.log; return; }
 for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json; do n=${p%%:*}; o=$S/ac_$1_$n.log; VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$R" -j2 --timeout 300 -V > $o 2>&1; echo "$1 $n: PASSED=$(grep -cE ' Passed ' $o) SKIPPED=$(grep -cE '\*\*\*Skipped' $o) VUID=$(grep -c VUID- $o)"; grep -E '\*\*\*(Failed|Exception|Timeout|Not Run)' $o | cut -c1-110; grep -E 'AGC graphics: ' $o | cut -c1-200; done; }
git checkout -q --detach local/combined; t combined
git checkout -q --detach upstream/main; git log --oneline -1; cmake -S . -B build > $S/ac_cmake.log 2>&1; t main
echo done
