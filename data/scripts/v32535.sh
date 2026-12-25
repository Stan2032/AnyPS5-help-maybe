#!/bin/bash
# after the c6 sweep: #32535 on main: BDA/flat suite with the validation layer on two Mesas; then size, RADV and hashes against main and PR 5
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/v32535; cd /home/user/proto-denorm || exit 1
until grep -qE 'C6 FINISHED|STOP' $S/c6/out.txt; do sleep 10; done; M=cf49d759856
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
git checkout -q -B local/v32535 $M && git merge -q --no-edit refs/scan25/32535 >/dev/null 2>&1 || { echo "STOP merge"; exit 1; }; echo "main $M + 32535 $(git rev-parse --short=11 refs/scan25/32535) = $(git rev-parse --short=11 HEAD)"
git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; B=build-spvt; RX='bda|flat_|global_|buffer_'
cmake -S . -B $B > $O/cmake.log 2>&1 || { echo "STOP cmake"; exit 1; }; T=$(python3 $S/agc_targets.py $B "$RX" 2>/dev/null); nice ninja -j4 -C $B $T > $O/build.log 2>&1 || { echo "STOP build"; grep -m3 error: $O/build.log; exit 1; }
for m in 2608:$S/lvp2608_icd.json 2528:/usr/share/vulkan/icd.d/lvp_icd.json; do n=${m%%:*}; L=$O/t_$n.log
 VK_ICD_FILENAMES=${m#*:} GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer ctest --test-dir $B -R "$RX" -j4 --timeout 300 -V > $L 2>&1
 echo "$n: pass=$(grep -cE '[0-9]+/[0-9]+ Test.* Passed ' $L) skip=$(grep -cE '\*\*\*Skipped' $L) fail=$(sed -n '/The following tests FAILED/,$p' $L | grep -cE '^\s+[0-9]+ - ') VUID=$(grep -c VUID- $L) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation' $L)"; sed -n '/The following tests FAILED/,$p' $L | grep -E '^\s+[0-9]+ - ' | cut -c1-90 | head -20; done
export REPO=$PWD BUILD=$PWD/build WORK=$S/hdr/work JOBS=4; T=$S/hdr/tools; D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp
git checkout -q -B local/pr5main $M && git merge -q --no-edit origin/topic/shader-bda-store-one-lookup-on-main >/dev/null 2>&1 || { echo "STOP merge pr5"; exit 1; }
for v in m2:$M v32535:local/v32535 pr5:local/pr5main; do l=${v%%:*}; git checkout -q ${v#*:} && git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > $O/cm_$l.log 2>&1; $T/build_harness.sh $l > $O/b_$l.log 2>&1 || { echo "STOP build $l"; grep -m3 error $O/b_$l.log; rm -f $D; exit 1; }; done
C="4_8_2 4_8_1 8_8_1 16_8_1"; for l in m2 v32535 pr5; do $T/emit_modules.sh $l $C 2>&1 | grep -oE '^.*spirv_words=[0-9]+'; done
for c in $C; do echo "size $c main $($T/inlined_size.sh $WORK/modules/m2_$c.spv) v32535 $($T/inlined_size.sh $WORK/modules/v32535_$c.spv) pr5 $($T/inlined_size.sh $WORK/modules/pr5_$c.spv)"; done
for l in v32535 pr5; do $T/check_hashes.sh m2 $l 1_8_1 2_8_1 4_8_2 2>&1 | cut -c1-120; done
for r in 1 2 3; do for c in 8_8_1 16_8_1; do for l in m2 v32535 pr5; do echo "radv $c $l #$r $( { env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 600 $S/bench_work/pipeline_cost $WORK/modules/${l}_$c.spv; } 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ')"; done; done; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || echo "DIRTY after"; echo "V32535 FINISHED $(date -u +%H:%M)"
