#!/bin/bash
# #32535 controls: bda_device without the layer (PR) and with it (main); then which part of the PR costs compile size/memory
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/v32535; cd /home/user/proto-denorm || exit 1; B=build-spvt; M=cf49d759856; SRC=core/shader/recompiler/SpirvBackend/src
until grep -qE 'U12 FINISHED|STOP' $S/u12/out.txt; do sleep 10; done
clean(){ [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty $1"; exit 1; }; }
sub(){ git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; }
run(){ # label icd layer test
 local L=$O/r2_$1_$3.log e=(); [ $3 = layer ] && e=(VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer)
 echo "$1 $3 $4: $(timeout 150 env GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 VK_ICD_FILENAMES=$2 "${e[@]}" python3 $S/itime/one.py $B $4 $L || echo "TIMED OUT 150s"; pkill -f 'tests/agc_driver_bda_device_tests' && echo "(killed)") | last: $(grep -vE '^\[?(Vulkan|INFO|DEBUG|LAYER)|layer|driver:' $L | tail -2 | cut -c1-140 | tr '\n' '~')"; }
bld(){ cmake -S . -B $B > $O/c_$1.log 2>&1 || { echo "STOP cmake $1"; exit 1; }; nice ninja -j4 -C $B $(python3 $S/agc_targets.py $B '^agc_driver_bda_device$|^agc_driver_flat_apertures_' 2>/dev/null) > $O/b2_$1.log 2>&1 || { echo "STOP build $1"; grep -m3 error: $O/b2_$1.log; exit 1; }; }
flat(){ GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json ctest --test-dir $B -R '^agc_driver_flat_apertures_' -j4 --timeout 300 > $O/f_$1.log 2>&1; echo "$1 flat_apertures pass=$(grep -c ' Passed ' $O/f_$1.log) skip=$(grep -c 'Skipped' $O/f_$1.log) fail=$(sed -n '/The following tests FAILED/,$p' $O/f_$1.log | grep -cE '^\s+[0-9]+ - ')"; }
clean a; git checkout -q --detach $M && sub; bld main; run main $S/lvp2608_icd.json plain agc_driver_bda_device; run main $S/lvp2608_icd.json layer agc_driver_bda_device; flat main
git checkout -q local/v32535 && sub; bld pr; run pr $S/lvp2608_icd.json plain agc_driver_bda_device; run pr2528 /usr/share/vulkan/icd.d/lvp_icd.json plain agc_driver_bda_device; flat pr
export REPO=$PWD BUILD=$PWD/build WORK=$S/hdr/work JOBS=4; T=$S/hdr/tools; D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp
for v in noprobe oldmark; do python3 $O/variant.py $v || { echo "STOP variant"; git checkout -q -- $SRC; exit 1; }; echo "$v: $(git diff --shortstat -- $SRC)"
 bld $v; run $v $S/lvp2608_icd.json plain agc_driver_bda_device; flat $v
 cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > /dev/null 2>&1; $T/build_harness.sh $v > $O/bh_$v.log 2>&1 || { echo "STOP harness $v"; rm -f $D; git checkout -q -- $SRC; exit 1; }; rm -f $D
 $T/emit_modules.sh $v 8_8_1 16_8_1 2>&1 | grep -oE '^.*spirv_words=[0-9]+'; echo "size 8_8_1 $v $($T/inlined_size.sh $WORK/modules/${v}_8_8_1.spv 2>&1 | tail -1)"; [ $v = oldmark ] || git checkout -q -- $SRC; done
git checkout -q -- $SRC; git checkout -q HEAD -- $D 2>/dev/null
for r in 1 2 3; do for c in 8_8_1 16_8_1; do for l in m2 v32535 noprobe oldmark; do echo "radv $c $l #$r $( { env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 600 $S/bench_work/pipeline_cost $WORK/modules/${l}_$c.spv; } 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ')"; done; done; done
clean end; echo "RUN2 FINISHED $(date -u +%H:%M)"
