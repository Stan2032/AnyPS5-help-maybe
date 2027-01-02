#!/bin/bash
# count.sh : every comparison on each renderer, with the fix and with #35010 alone
S=/tmp/claude-0/s/148478877255/scratchpad; O=$S/rd
r(){ env LD_LIBRARY_PATH=$O/$1 GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$2 timeout 100 $O/count_tests $4 > $O/c.$1.$3$4.txt 2>&1; echo "$1 $3 $4 rc=$? same $(grep -c '^CMP same' $O/c.$1.$3$4.txt) diff $(grep -c '^CMP DIFF' $O/c.$1.$3$4.txt) VUID $(grep -c VUID- $O/c.$1.$3$4.txt)"; }
for a in $*; do for p in "$S/mesa/lvp26.2.6.json 2626" "$S/mesa/lvp26.0.8.json 2608" "/usr/share/vulkan/icd.d/lvp_icd.json 2528"; do set -- $p; (r $a $1 $2 --store-formats; r $a $1 $2 --store-formats-d16) & done; wait; done
