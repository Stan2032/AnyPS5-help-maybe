#!/bin/bash
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/alloc; cd /home/user/proto-denorm || exit 1; B=build-spvt
R='^agc_(driver_draw_allocations|recorder_kept_bytes|driver_storage_cache.*|driver_recorder|driver_dispatch_allocations.*|driver_device_allocations.*|driver_allocation.*)$'
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1
git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cmake.log 2>&1 || { echo CMAKE FAIL; exit 1; }
T=$(python3 $S/agc_targets.py $B "$R"); nice ninja -j4 -C $B $T > $O/b.log 2>&1 || { echo "BUILD FAIL $(grep -m1 ' error: ' $O/b.log)"; exit 1; }
echo "$1 $(git rev-parse --short=11 HEAD) $(git diff --stat | tail -1) built $(date -u +%H:%M)"
for icd in /usr/share/vulkan/icd.d/lvp_icd.json $S/lvp2608_icd.json $S/lvp2626_icd.json; do n=$(basename $icd .json); L=$O/$1.$n.log
 VK_ICD_FILENAMES=$icd ctest --test-dir $B -R "$R" -j3 --timeout 120 --output-on-failure > $L 2>&1
 echo "  $n: pass=$(grep -cE ' Passed ' $L) skip=$(grep -cE 'Skipped' $L | head -1) fail: $(grep -E '\*\*\*(Failed|Timeout|Exception)' $L | grep -oE 'agc_[a-z0-9_]+' | sort -u | tr '\n' ' ')"
done
VK_ICD_FILENAMES=$S/lvp2608_icd.json ctest --test-dir $B -R '^agc_driver_draw_allocations$' -V > $O/$1.census.log 2>&1; grep -hoE '\[[a-z, ]+\]: [0-9]+ allocations made on every draw' $O/$1.census.log | sort -u | sed 's/^/  /'; grep -hoE '\[[a-z, ]+\] per draw: .*' $O/$1.census.log | sed 's/^/  /'
