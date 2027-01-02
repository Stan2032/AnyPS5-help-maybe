#!/bin/bash
# pix.sh LIBDIR|- [ICD] : pixel shader that picks its T# by a branch, with null pointers
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wmain; cd $W
[ "$1" != - ] && export LD_LIBRARY_PATH=$1
env GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 APS5_NO_PIPELINE_JOURNAL=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=${2:-/usr/share/vulkan/icd.d/lvp_icd.json} timeout 100 stdbuf -o0 $W/build/tests/agc_driver_fuzz_pixel_pointer_tests 2>&1 | grep -aE '^PIXEL|BDA|write-back|VUID|rror' | cut -c1-200
