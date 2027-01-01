#!/bin/bash
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/bench/bench/compute-shader-cost; W=$S/p5n/work; export WORK=$W REPO=$S/ts BUILD=$S/ts/build XDG_RUNTIME_DIR=$S/flip/xdg MESA_SHADER_CACHE_DISABLE=true
mkdir -p $W/modules $W/programs $W/results; C="4_8_9 4_8_2 4_8_1 8_8_1 16_8_1"
for v in main pr5; do bash emit_modules.sh $v $C 2>&1 | cut -c1-160; done
for c in $C; do a=$W/modules/main_$c.spv; b=$W/modules/pr5_$c.spv; echo "$c words $(($(stat -c %s $a)/4)) -> $(($(stat -c %s $b)/4)) inlined $(./inlined_size.sh $a) -> $(./inlined_size.sh $b) $(cmp -s $a $b && echo IDENTICAL) $(spirv-val --target-env vulkan1.3 $b > /dev/null 2>&1 && echo valid || echo INVALID)"; done
echo "SIZES DONE $(date -u +%H:%M)"; bash check_hashes.sh main pr5 1_8_1 2_8_1 4_8_2 2>&1 | tail -12 | cut -c1-200; echo "HASHES DONE $(date -u +%H:%M)"
SH=$S/bench/work/mesa/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so; r(){ AMDGPU_GPU_ID=navi21 LD_PRELOAD=$SH VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/radeon_icd.json timeout 300 $S/bench/work/pipeline_cost $1 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+' | tr '\n' ' '; }
for i in 1 2 3 4 5; do for c in 4_8_2 4_8_1 8_8_1; do o="main pr5"; [ $((i%2)) = 0 ] && o="pr5 main"; for v in $o; do echo "RADV $i $c $v $(r $W/modules/${v}_$c.spv)"; done; done; done
for i in 1 2 3; do o="main pr5"; [ $((i%2)) = 0 ] && o="pr5 main"; for v in $o; do echo "RADV $i 16_8_1 $v $(r $W/modules/${v}_16_8_1.spv)"; done; done
for c in 4_8_2 4_8_1 8_8_1; do for v in main pr5; do echo "STATS $c $v $(AMDGPU_GPU_ID=navi21 LD_PRELOAD=$SH VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/radeon_icd.json timeout 200 $S/bench/stats/pipeline_stats $W/modules/${v}_$c.spv 2>&1 | grep -iE 'code size|latency|throughput|instructions|sgpr|vgpr' | tr -s ' ' | tr '\n' ';' | cut -c1-500)"; done; done; echo "MEAS DONE $(date -u +%H:%M)"
