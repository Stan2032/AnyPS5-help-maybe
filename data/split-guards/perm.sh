#!/bin/bash
# perm.sh LIB...: the permanent test against each driver
S=/tmp/claude-0/s/148478877255/scratchpad
for v in "$@"; do out=$(env LD_LIBRARY_PATH=$S/wv/lib_$v GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 APS5_NO_PIPELINE_JOURNAL=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 60 $S/wmain/build/tests/agc_driver_descriptor_web_faults_tests 2>&1); r=$?; echo "$v: exit $r  $(echo "$out" | grep -aoE 'descriptor web faults: [^:]*' | tail -1 | cut -c1-190)"; done
