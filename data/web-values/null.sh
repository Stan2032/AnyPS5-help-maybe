#!/bin/bash
S=/tmp/claude-0/s/148478877255/scratchpad; cd ${TREE:-$S/wmain}/build
env LOCAL_NULL=$1 GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json ./tests/agc_driver_descriptor_web_faults_tests 2>&1 | grep -E 'LOCAL|descriptor|rror' | sed 's/\[gpu\] sampled texture cache.*//' | cut -c1-260
