#!/bin/bash
# lift.sh ICD WIDTH NAME [tree build list]
S=/tmp/claude-0/s/148478877255/scratchpad; O=$S/l32; cd ${4:-$S/w28866}; ulimit -c 0
env LP_NATIVE_VECTOR_WIDTH=$2 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$1 ctest --test-dir ${5:-build-28866} -R "^($(paste -sd'|' ${6:-$O/list_bindless.txt}))\$" -j2 --timeout 300 -V > $O/$3.log 2>&1
L=$O/$3.log; echo "$3: pass=$(grep -cE ' Passed ' $L) skip=$(grep -cE '^ *[0-9]+/[0-9]+ .*\*\*\*Skipped' $L) fail=$(grep -cE '^ *[0-9]+/[0-9]+ .*\*\*\*(Failed|Exception|Timeout)' $L) VUID=$(grep -c VUID- $L)"; grep -E '^ *[0-9]+/[0-9]+ .*\*\*\*(Failed|Exception|Timeout)' $L | sed -E 's/ +Test *#[0-9]+: / /; s/\.\.+//' | cut -c1-110
