#!/bin/bash
# waits for after.sh; upper bound of removing the BDA table-header checks: size, RADV, lavapipe hashes
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; T=$S/hdr/tools; export REPO=/home/user/proto-denorm BUILD=/home/user/proto-denorm/build WORK=$S/hdr/work JOBS=4
until grep -qE 'AFTER FINISHED|STOPPED|FAIL|NO TARGETS' $S/after.out 2>/dev/null; do sleep 10; done
cd $REPO || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
git checkout -q --detach upstream/main && git -c protocol.file.allow=always submodule update --init --recursive -q; echo "main $(git rev-parse --short=11 HEAD)"
D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp; cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > $S/hdr/cmake.log 2>&1 || { echo "STOP cmake"; rm -f $D; exit 1; }
$T/build_harness.sh base > $S/hdr/b_base.log 2>&1 || { echo "STOP build base"; grep -m3 error $S/hdr/b_base.log; exit 1; }
python3 $S/hdr/drop.py || { git checkout -q -- core; echo "STOP patch"; exit 1; }
$T/build_harness.sh nohdr > $S/hdr/b_nohdr.log 2>&1 || { echo "STOP build nohdr"; grep -m3 error $S/hdr/b_nohdr.log; git checkout -q -- core; exit 1; }
git checkout -q -- core; cmp -s $WORK/base/libSceAgcDriver.prx $WORK/nohdr/libSceAgcDriver.prx && { echo "STOP same library"; exit 1; }
C="4_8_2 4_8_1 8_8_1 16_8_1"; for l in base nohdr; do $T/emit_modules.sh $l $C 2>&1 | cut -c1-160; done
for c in $C; do echo "size $c base $($T/inlined_size.sh $WORK/modules/base_$c.spv) nohdr $($T/inlined_size.sh $WORK/modules/nohdr_$c.spv)"; done
$T/check_hashes.sh base nohdr 1_8_1 2_8_1 4_8_2 2>&1 | cut -c1-200
for r in 1 2 3; do for c in 8_8_1 16_8_1; do for l in base nohdr; do echo "radv $c $l #$r $( { env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 600 $S/bench_work/pipeline_cost $WORK/modules/${l}_$c.spv; } 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ')"; done; done; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || echo "DIRTY after"; echo "HDR FINISHED"
