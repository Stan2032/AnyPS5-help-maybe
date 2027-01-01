#!/bin/bash
# the three descriptor tests, on one Mesa, with a chosen driver library (empty = the one in the build tree)
S=/tmp/claude-0/s/148478877255/scratchpad; icd=$1; tag=$2; lib=$3; RE=${4:-'^agc_(shader_memory|driver_waterfall_images|driver_descriptor_web_faults)'}
export GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$icd
[ -n "$lib" ] && export LD_LIBRARY_PATH=$lib
L=$S/lc/t3.$tag.log; ctest --test-dir ${BUILD:-$S/wmain/build} -R "$RE" -j2 --timeout 300 -V > $L 2>&1
echo "$tag: pass $(grep -cE 'Test +#[0-9]+: .*Passed' $L) skip $(grep -cE 'Test +#[0-9]+: .*Skipped' $L) fail $(grep -cE 'Test +#[0-9]+: .*(Failed|Timeout|Exception|Not Run)' $L) VUID $(grep -c 'VUID-' $L) layer $(grep -c 'Insert instance layer' $L)"; grep -E 'Test +#[0-9]+: ' $L | cut -c1-120
