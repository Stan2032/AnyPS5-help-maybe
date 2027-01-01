#!/bin/bash
# one test on the 32-lane renderer
S=/tmp/claude-0/s/148478877255/scratchpad; export LP_NATIVE_VECTOR_WIDTH=1024 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$S/mesa/lvp32l.json
[ -n "$3" ] && export LD_LIBRARY_PATH=$3
L=$S/lc/one.$2.log; ctest --test-dir ${BUILD:-$S/wmain/build} -R "$1" -j1 --timeout 300 -V > $L 2>&1
echo "$2: $(grep -E 'Test +#[0-9]+: ' $L | cut -c1-110 | tr '\n' ';') VUID $(grep -c 'VUID-' $L) layer $(grep -c 'Insert instance layer' $L)"; grep -aE '^[0-9]+: AGC|^[0-9]+: .*(was not|did not|wrong|expected)' $L | cut -c1-330 | head -5
