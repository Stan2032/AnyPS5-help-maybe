#!/bin/bash
# quick.sh REF: build and run the store-format test at REF
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; git checkout -q --detach $1 || exit 1
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
nice ninja -C build agc_driver_image_table_tests > $S/q.b 2>&1 || { echo STOP; grep -m4 error: $S/q.b; exit 1; }
for a in --store-formats --store-formats-d16; do timeout 100 build/tests/agc_driver_image_table_tests $a > $S/q$a.log 2>&1; c=$?; echo "$(git rev-parse --short=11 HEAD) $a rc=$c VUID=$(grep -c VUID- $S/q$a.log) $(tail -1 $S/q$a.log | cut -c1-230)"; done; echo QUICK DONE
