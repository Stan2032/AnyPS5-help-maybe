#!/bin/bash
# t32.sh TREE TAG REGEX : like t.sh, on the private 32-lane renderer
S=/tmp/claude-0/s/148478877255/scratchpad; cd $1
env LP_NATIVE_VECTOR_WIDTH=1024 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$S/mesa/lvp32l.json timeout 1700 ctest --test-dir build -R "$3" -j1 --timeout 300 -V > $S/wv/$2.log 2>&1
echo "$2: $(grep -cE 'Test +#[0-9]+: .* Passed ' $S/wv/$2.log) pass, $(grep -cE '\*\*\*Skipped' $S/wv/$2.log) skip, $(grep -E 'Test +#[0-9]+: ' $S/wv/$2.log | grep -vcE ' Passed |\*\*\*Skipped') other, VUID $(grep -c 'VUID-' $S/wv/$2.log), layer lines $(grep -c 'Insert instance layer' $S/wv/$2.log)"
grep -E 'Test +#[0-9]+: ' $S/wv/$2.log | grep -vE ' Passed |\*\*\*Skipped' | cut -c1-140
