#!/bin/bash
# after updlane: verify PR 12 (push if green), stress the constant-capture test, verify PR 6 (push if green)
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
for i in $(seq 1 400); do tail -1 $S/updlane24.txt | grep -q '^done' && break; sleep 10; done
tail -1 $S/updlane24.txt | grep -q '^done' || { echo "updlane did not finish"; exit 1; }
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short | grep -v '^??')" ] || { echo DIRTY; exit 1; }
export ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true
echo "== PR 12"; git checkout -q --detach local/pr12 && git log --oneline -1; git merge-base --is-ancestor origin/topic/shader-table-store-shared-texel HEAD || { echo "not a fast-forward"; exit 1; }
git -c protocol.file.allow=always submodule update --init --recursive -q 2>&1 | grep -i fatal | head -2; cmake -S . -B build > $S/a24_cmake.log 2>&1 || exit 1
R='^(agc_shader_memory|agc_shader_disk_cache|agc_driver_(image|mesh_image|nested|pointer|sampler_table|runtime_images|storage|bindless|waterfall|d16|pixel_sample))'
T=$(ctest --test-dir build -N -V -R "$R" 2>/dev/null | grep -oE 'Test command: [^ ]+' | sed 's|.*/tests/|tests/|; s|"||g' | grep '^tests/' | sort -u | tr '\n' ' '); echo "programs $(echo $T | wc -w)"
nice ninja -C build $T tests/agc_driver_dumped_constant_capture_tests > $S/a24_b12.log 2>&1 || { echo "BUILD FAIL"; grep -m3 error: $S/a24_b12.log; exit 1; }
ok=1; for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json; do n=${p%%:*}; o=$S/a24_t12_$n.log
 VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$R" -j3 --timeout 300 -V > $o 2>&1
 echo "$n: PASSED=$(grep -cE ' Passed ' $o) SKIPPED=$(grep -cE '\*\*\*Skipped' $o) VUID=$(grep -c VUID- $o) $(grep -E '% tests passed' $o) | $(grep -ohE 'image table store formats: [0-9]+ stores match' $o | sort | uniq -c | tr '\n' ' ')"; grep -E '\*\*\*(Failed|Exception|Timeout|Not Run)' $o | head -8 | cut -c1-120
 grep -q ' 0 tests failed' $o && ! grep -q VUID- $o || ok=0; done
c=$(python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1); echo "$c"; echo "$c" | grep -q 'All conventions checks passed' || ok=0
[ $ok = 1 ] && { git push -q origin local/pr12:topic/shader-table-store-shared-texel 2>&1 | grep -v '^remote' | tail -2; git fetch -q origin; echo "PR12 PUSHED $(git rev-parse --short=11 origin/topic/shader-table-store-shared-texel)"; } || echo "PR12 NOT PUSHED"
echo "== constant capture, normal build"; D=build/tests/agc_driver_dumped_constant_capture_tests
st(){ f=0; for i in $(seq 1 30); do APS5_NO_PIPELINE_JOURNAL=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json timeout 60 $D > $S/a24_dc.log 2>&1 || { f=$((f+1)); m=$(grep -E 'dumped constant' $S/a24_dc.log | head -1 | cut -c1-140); }; done; echo "$1: $f of 30 fail $m"; }
st idle; P=(); for i in $(seq 1 12); do (while :; do :; done) & P+=($!); done; st "12 busy loops"; kill "${P[@]}"; wait "${P[@]}" 2>/dev/null
echo "== PR 6"; git checkout -q --detach local/pr6 && git log --oneline -1; git merge-base --is-ancestor origin/topic/shader-spirv-opt-inline HEAD || { echo "not a fast-forward"; exit 1; }
cmake -S . -B build-spvt > $S/a24_cmake6.log 2>&1 || { echo "CMAKE FAIL"; exit 1; }
R6='spirv_optim|^agc_shader_memory$|^agc_driver_waterfall_images$'; T=$(ctest --test-dir build-spvt -N -V -R "$R6" 2>/dev/null | grep -oE 'Test command: [^ ]+' | sed 's|.*/tests/|tests/|; s|"||g' | grep '^tests/' | sort -u | tr '\n' ' '); echo "programs: $T"
nice ninja -C build-spvt $T > $S/a24_b6.log 2>&1 || { echo "BUILD FAIL"; grep -m3 error: $S/a24_b6.log; exit 1; }
o=$S/a24_t6.log; VK_ICD_FILENAMES=$S/lvp2608_icd.json ctest --test-dir build-spvt -R "$R6" -j3 --timeout 300 -V > $o 2>&1; echo "PASSED=$(grep -cE ' Passed ' $o) SKIPPED=$(grep -cE '\*\*\*Skipped' $o) $(grep -E '% tests passed' $o)"; grep -E '\*\*\*(Failed|Timeout|Not Run)' $o | head -5
c=$(python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1); echo "$c"
grep -q ' 0 tests failed' $o && [ "$(grep -cE ' Passed ' $o)" -gt 0 ] && echo "$c" | grep -q 'All conventions checks passed' && { git push -q origin local/pr6:topic/shader-spirv-opt-inline 2>&1 | grep -v '^remote' | tail -2; git fetch -q origin; echo "PR6 PUSHED $(git rev-parse --short=11 origin/topic/shader-spirv-opt-inline)"; } || echo "PR6 NOT PUSHED"
echo done
