#!/bin/bash
# one.sh LIBDIR|- : one process per case, so the driver's repeated-message filter cannot hide a fault
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wmain; cd $W
[ "$1" != - ] && export LD_LIBRARY_PATH=$1
for c in s01 s10 s11 h00 h01 h02 h10 h11 h12 h20 h21 h22; do env LOCAL_ONE=$c GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 APS5_NO_PIPELINE_JOURNAL=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 60 $S/wv/one_tests 2>&1 | grep -aE '^REPORT|terminate|what' | cut -c1-200; done
