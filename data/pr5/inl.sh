#!/bin/bash
# opt-in inlining before the driver, against the default, on main's modules; RADV navi21 through the shim
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/bench/bench/compute-shader-cost; W=$S/bench/work; export WORK=$W REPO=$S/ts BUILD=$S/ts/build
run(){ AMDGPU_GPU_ID=navi21 LD_PRELOAD=$W/mesa/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/radeon_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 200 $W/pipeline_cost $1 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+' | tr '\n' ' '; }
bash emit_modules.sh main 16_8_1 | cut -c1-100
for c in 8_8_1 16_8_1; do python3 -I clear_dont_inline.py $W/modules/main_$c.spv $S/bench/inl/n2_$c.spv > /dev/null; spirv-opt --wrap-opkill --merge-return --inline-entry-points-exhaustive --eliminate-dead-functions $S/bench/inl/n2_$c.spv -o $S/bench/inl/m_$c.spv || exit 1; echo "$c words $(($(stat -c %s $W/modules/main_$c.spv)/4)) -> $(($(stat -c %s $S/bench/inl/m_$c.spv)/4)), calls left $(spirv-dis $S/bench/inl/m_$c.spv | grep -c OpFunctionCall)"; done
for r in 1 2; do for c in 8_8_1 16_8_1; do echo "$c default: $(run $W/modules/main_$c.spv)"; echo "$c inlined: $(run $S/bench/inl/m_$c.spv)"; done; done; echo INL DONE
