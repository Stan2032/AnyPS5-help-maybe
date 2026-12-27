#!/bin/bash
# after the lane update: main against main + header check at entry (hfix/apply.py): size, hashes, RADV (2 rounds); then the BDA tests with the layer on two Mesas
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/hfix; cd /home/user/proto-denorm || exit 1; M=4ccdec672f0
until grep -aqE 'LANE3 FINISHED|FETCH FAILED' $S/upd3.out; do sleep 5; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
export REPO=$PWD BUILD=$PWD/build WORK=$S/hdr/work JOBS=4; T=$S/hdr/tools; D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp
git checkout -q -B local/hfix $M && git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
for l in hbase hnew; do [ $l = hnew ] && { python3 $O/apply.py || { echo "STOP apply"; exit 1; }; git diff --stat | cat; git commit -qam "local: header check at entry"; }; cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > $O/cm_$l.log 2>&1; $T/build_harness.sh $l > $O/b_$l.log 2>&1 || { echo "STOP build $l"; grep -m5 'error' $O/b_$l.log | cut -c1-250; rm -f $D; exit 1; }; echo "built $l $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"; rm -f $D; done
C="4_8_2 4_8_1 8_8_1 16_8_1"; for l in hbase hnew; do $T/emit_modules.sh $l $C 2>&1 | grep -oE '^.*spirv_words=[0-9]+'; done
for c in $C; do spirv-val --target-env vulkan1.3 --scalar-block-layout $WORK/modules/hnew_$c.spv > $O/val_$c.txt 2>&1 && echo "valid $c" || head -2 $O/val_$c.txt; done
sz() { r=$($T/inlined_size.sh $1 2>$O/sz.err); echo "${r:-overflow}"; }
for c in $C; do echo "size $c main $(sz $WORK/modules/hbase_$c.spv) fix $(sz $WORK/modules/hnew_$c.spv)"; done
$T/check_hashes.sh hbase hnew 1_8_1 2_8_1 4_8_2 2>&1 | cut -c1-120
for r in 1 2; do for c in 8_8_1 16_8_1; do for l in hbase hnew; do echo "radv $c $l #$r $( { env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 600 $S/bench_work/pipeline_cost $WORK/modules/${l}_$c.spv; } 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ')"; done; done; done
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
RX='^(agc_(.*bda.*|driver_buffer.*|driver_flat.*|driver_global.*|driver_scalar.*|shader_memory.*|shader_recompiler.*|driver_mesh.*)|shader_memory_decoder_tolerance)$'
nice ninja -j4 -C build $(python3 $S/agc_targets.py build "$RX" 2>/dev/null) > $O/build.log 2>&1 || { echo "STOP test build"; grep -m3 error: $O/build.log; exit 1; }
for i in /usr/share/vulkan/icd.d/lvp_icd.json $S/lvp2608_icd.json; do L=$O/t_$(basename $i .json).log; VK_ICD_FILENAMES=$i ctest --test-dir build -R "$RX" -j3 --timeout 300 -V > $L 2>&1; echo "$(basename $i .json): pass=$(grep -cE 'Test +#.* Passed ' $L) skip=$(grep -cE 'Test +#.*\*\*\*Skipped' $L) VUID=$(grep -c 'VUID-' $L) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation"' $L) fail: $(grep -E 'Test +#.*\*\*\*(Failed|Timeout|Exception|Not Run)' $L | grep -oE '(agc|shader)_[a-z0-9_]+' | sort -u | tr '\n' ' ')"; done
git checkout -q --detach $M; echo "HFIX FINISHED $(date -u +%H:%M)"
