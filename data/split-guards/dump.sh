#!/bin/bash
# dump.sh INPUT DIR [LIBDIR|-]: run one prepared input with the IR dump on, keep the whole log
S=/tmp/claude-0/s/148478877255/scratchpad; mkdir -p $2; cd $2; [ -n "$3" ] && [ "$3" != - ] && export LD_LIBRARY_PATH=$3
: > full.log; env PF_LOG=$2/full.log APS5_DUMP_IR=all GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 APS5_NO_PIPELINE_JOURNAL=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json timeout 30 $S/wmain/build/tests/agc_driver_fuzz_pointers_tests $1 out.bin > run.log 2>&1
grep -a '==== IR\|EXCEPTION' full.log | cut -c1-140
