#!/bin/bash
# rep.sh LIBDIR|- [ICD] : per-shape report of the unreadable-path cases
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wmain; cd $W
[ "$1" != - ] && export LD_LIBRARY_PATH=$1
env LOCAL_REPORT=1 GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 APS5_NO_PIPELINE_JOURNAL=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=${2:-/usr/share/vulkan/icd.d/lvp_icd.json} timeout 160 $S/wv/report2_tests 2>&1 | grep -aE '^SHAPE|^REPORT|VUID|terminate|what' | cut -c1-230
