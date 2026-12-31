#!/bin/bash
# quick.sh WIDTH name... : each test alone, last line and exit code
S=/tmp/claude-0/s/148478877255/scratchpad; W=$1; shift; cd ${T:-$S/ts}
for t in "$@"; do c=$(ctest --test-dir ${B:-build-on} -R "^$t\$" -N -V | grep 'Test command:' | sed 's/.*Test command: //' | tr -d '"'); LP_NATIVE_VECTOR_WIDTH=$W MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$S/mesa/lvp32l.json timeout ${L:-60} $c > $S/skips/q_$W.$t.log 2>&1; echo "$t rc=$? vuid=$(grep -c VUID- $S/skips/q_$W.$t.log) | $(grep -vE 'rsp\+|stack words|\[features' $S/skips/q_$W.$t.log | tail -1 | cut -c1-140)"; done
