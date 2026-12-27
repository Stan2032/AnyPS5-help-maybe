#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/flake; cd /home/user/proto-denorm || exit 1; B=build-spvt
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json
r(){ rm -f $O/$1.*; for j in 1 2; do ctest --test-dir $B -R '^agc_driver_pipelined_dma_plan_verify$' --repeat until-fail:1 --timeout 60 > /dev/null 2>&1; done; seq 150 | xargs -P$2 -I{} bash -c "ctest --test-dir $B -R '^agc_driver_pipelined_dma_plan_verify\$' --timeout 60 --output-on-failure --output-log $O/$1.{} > /dev/null 2>&1"; echo "$1 (x$2 at once): runs=$(ls $O/$1.* | wc -l) fail=$(grep -lE '\*\*\*(Failed|Timeout|Exception)' $O/$1.* | wc -l)"; cat $O/$1.* | grep -E '^pipelined DMA:' | sort | uniq -c; }
b(){ cmake -S . -B $B > $O/cm.log 2>&1; nice ninja -C $B $(python3 $S/agc_targets.py $B '^agc_driver_pipelined_dma_plan_verify$') > $O/b.log 2>&1 || { echo BUILD FAIL; exit 1; }; }
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git checkout -q --detach 8fdb3d2486a; b; r main 4; r main1 2
git merge -q --no-edit origin/topic/agc-draw-snapshot-epoch-zero > /dev/null 2>&1 || { echo MERGE FAIL; exit 1; }; b; r pr1 4; r pr11 2
echo "FLAKE FINISHED $(date -u +%H:%M)"
