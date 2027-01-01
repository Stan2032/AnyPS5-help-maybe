#!/bin/bash
# run.sh TREE ICD WIDTH ARG MASKS NAME
S=/tmp/claude-0/s/148478877255/scratchpad; ulimit -c 0; cd $S/$1/build
env PROBE_MASKS=$5 GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=$3 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$2 timeout 1500 tests/agc_driver_image_table_tests $4 > $S/masks/$6.log 2>&1; rc=$?
echo "$6: rc=$rc $(grep -a PROBE $S/masks/$6.log) VUID=$(grep -ac VUID- $S/masks/$6.log) $(grep -a -m1 -iE 'terminate|what\(\)|faulted|wrote nothing' $S/masks/$6.log | cut -c1-200)"
