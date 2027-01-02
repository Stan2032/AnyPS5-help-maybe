#!/bin/bash
# t.sh TREE ICD TAG REGEX  : run the tests of TREE that match, 8 lanes, layer on
S=/tmp/claude-0/s/148478877255/scratchpad; T=$1; I=$2; G=$3; R=$4; cd $T
env GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$I timeout 1700 ctest --test-dir build -R "$R" -j2 --timeout 300 -V > $S/wv/$G.log 2>&1
echo "$G: $(grep -cE 'Test +#[0-9]+: .* Passed ' $S/wv/$G.log) pass, $(grep -cE '\*\*\*Skipped' $S/wv/$G.log) skip, $(grep -E 'Test +#[0-9]+: ' $S/wv/$G.log | grep -vcE ' Passed |\*\*\*Skipped') other, VUID $(grep -c 'VUID-' $S/wv/$G.log), layer lines $(grep -c 'Insert instance layer' $S/wv/$G.log)"
grep -E 'Test +#[0-9]+: ' $S/wv/$G.log | grep -vE ' Passed |\*\*\*Skipped' | cut -c1-140
