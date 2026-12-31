#!/bin/bash
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; FIX=$(git -C $S/hdr rev-parse HEAD); BASE=$(git merge-base upstream/main $FIX); git checkout -q --detach $FIX || exit 1; git status --short --ignore-submodules | head -3
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
git -c protocol.file.allow=always submodule update --init --recursive > $S/q.sub 2>&1 || echo "SUBMODULE WARN"
cmake -S . -B build > $S/q.cm 2>&1; nice ninja -C build agc_driver_image_table_tests > $S/q.b 2>&1 || { echo "STOP quick build"; grep -m4 error: $S/q.b; exit 1; }
for a in --store-formats --store-formats-d16; do timeout 300 build/tests/agc_driver_image_table_tests $a > $S/q$a.log 2>&1; echo "quick fix $a rc=$? $(tail -1 $S/q$a.log | cut -c1-250)"; done
bash $S/pr12_full.sh fix2
git checkout -q $BASE -- core/shader; bash $S/pr12_full.sh control2
grep -hE 'store formats:' $S/f_control2.log | cut -c1-250
git checkout -q -f --detach $FIX; git status --short --ignore-submodules | head -3; echo CHAIN DONE
bash $S/size.sh
