#!/bin/bash
# waits for updlane2, then the second look, then PR 6's tests (all use proto-denorm, one at a time)
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; P6=180b7c5295e9215f40753cc66fd28d8509a1158c
until grep -qE '^done$' $S/updlane2.out; do sleep 10; done
$S/second.sh > $S/second.out 2>&1; grep -q 'SECOND FINISHED' $S/second.out || { echo "SECOND STOPPED"; tail -3 $S/second.out; exit 1; }
cd /home/user/proto-denorm || exit 1
git checkout -q --detach $P6 && git -c protocol.file.allow=always submodule update --init --recursive -q; cmake -S . -B build-spvt > $S/p6_cmake.log 2>&1 || { echo "P6 CMAKE FAIL"; exit 1; }
RX='^(agc_spirv_optimizer.*|agc_.*_(full|none|inline)|agc_shader_memory|agc_shader_disk_cache|agc_shader_device_profile)$'
T=$(python3 $S/agc_targets.py build-spvt "$RX" 2>/dev/null); [ -n "$T" ] || { echo "P6 NO TARGETS"; exit 1; }
nice ninja -j4 -C build-spvt $T > $S/p6_build.log 2>&1 || { echo "P6 BUILD FAIL"; grep -m3 error: $S/p6_build.log; exit 1; }
for m in 25:/usr/share/vulkan/icd.d/lvp_icd.json 26:$S/lvp2608_icd.json; do VK_ICD_FILENAMES=${m#*:} GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ctest --test-dir build-spvt -R "$RX" -j3 --timeout 300 -V > $S/p6_${m%%:*}.log 2>&1; echo "P6 ${m%%:*}: PASSED=$(grep -cE ' Passed ' $S/p6_${m%%:*}.log) SKIPPED=$(grep -cE 'Skipped' $S/p6_${m%%:*}.log) FAILED=$(grep -cE '\*\*\*(Failed|Exception|Timeout|Not Run)' $S/p6_${m%%:*}.log)"; done
echo "P6 inline tests run: $(grep -E '_inline .*(Passed|Failed|Skipped)' $S/p6_26.log | grep -oE 'agc_[a-z0-9_]*_inline .*' | tr -s '. ' | tr '\n' ';')"; echo "P6 conventions: $(python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1)"; echo "AFTER FINISHED"
