#!/bin/bash
# $1 label, $2 build log: word counts then RADV create time/peak for 1, 8, 28 table stores, 3 runs each, against the main modules full_N
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm
until grep -q '^build=' $2; do sleep 1; done
grep -q '^build=0' $2 || { grep -A3 error $2 | head -20; exit 1; }
export ANYPS5_NO_SHADER_CACHE=1
for n in 1 8 28; do APS5_BENCH_SPV=$S/caps/$1_$n.spv build/tests/agc_shader_memory_tests --bench-table-stores $n 0 2>&1 | grep -E '^stores=|rror' | sed "s/^/$1 /" & done; wait
SV=$(ls $S/*/spirv-val $S/*/*/spirv-val $S/*/*/*/spirv-val /usr/bin/spirv-val 2>/dev/null | head -1); [ -n "$SV" ] && for n in 1 28; do $SV --target-env vulkan1.3 $S/caps/$1_$n.spv && echo "spirv-val $1_$n ok"; done
for r in 1 2 3; do for n in 1 8 28; do for t in full $1; do
  echo "$t stores=$n run=$r $( { env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 120 $S/bench_work/pipeline_cost $S/caps/${t}_$n.spv; } 2>&1 | grep -oE '(create_ms|peak[a-z_]*|code[a-z_]*)=[0-9.]+' | tr '\n' ' ')"
done; done; done | sort
echo done
