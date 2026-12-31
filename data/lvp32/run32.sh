#!/bin/bash
# usage: run32.sh WIDTH LISTFILE NAME  - runs ctest names in LISTFILE on the private 32-lane lavapipe
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; export LP_NATIVE_VECTOR_WIDTH=$1 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=$S/mesa/lvp32l.json VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
ctest --test-dir build-on -R "^($(paste -sd'|' $2))\$" -j4 --timeout 100 -V > $S/skips/$3.log 2>&1
L=$S/skips/$3.log; echo "$3 width=$1: pass=$(grep -cE ' Passed ' $L) skip=$(grep -cE '\*\*\*Skipped' $L) fail=$(grep -cE '^ *[0-9]+/[0-9]+ .*\*\*\*(Failed|Exception|Timeout)' $L) VUID=$(grep -c VUID- $L)"; grep -E '^ *[0-9]+/[0-9]+ .*\*\*\*(Failed|Exception|Timeout)' $L | sed 's/ Test *//' | cut -c1-130
