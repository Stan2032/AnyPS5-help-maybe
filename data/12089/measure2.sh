#!/bin/bash
# distinct stores: words, spirv-val, RADV create/peak; then image types 1D, 3D and 2D array through table vs bound image
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm; export ANYPS5_NO_SHADER_CACHE=1
for b in main proto; do for n in 8 28; do APS5_BENCH_SPV=$S/caps/dist_${b}_$n.spv $S/caps/bin/bench_$b --bench-table-stores $n 1 2>&1 | grep -E '^stores=|rror' | sed "s/^/$b /" & done; done; wait
SV=$(ls $S/*/spirv-val $S/*/*/spirv-val $S/*/*/*/spirv-val /usr/bin/spirv-val 2>/dev/null | head -1); for n in 8 28; do $SV --target-env vulkan1.3 $S/caps/dist_proto_$n.spv && echo "spirv-val proto $n ok"; done
for r in 1 2 3; do for n in 8 28; do for b in main proto; do echo "$b distinct=$n run=$r $(env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 60 $S/bench_work/pipeline_cost $S/caps/dist_${b}_$n.spv 2>/dev/null | tail -1 | cut -c1-160)"; done; done; done | sort
