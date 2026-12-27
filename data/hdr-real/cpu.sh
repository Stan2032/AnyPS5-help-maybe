#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/hreal; n=shader_217207ec00
export LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true
TIMEFORMAT='%U %R'
for r in $(seq 1 12); do o="base hdr p5"; [ $((r%2)) = 0 ] && o="p5 hdr base"; for l in $o; do echo "$r $l $( { time LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so timeout 200 taskset -c 2 $S/bench_work/pipeline_cost $O/$l/$n/frozen.spv_ >/dev/null 2>&1; } 2>&1 )"; done; done
echo CPU FINISHED
