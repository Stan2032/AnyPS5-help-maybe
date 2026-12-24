#!/bin/bash
# on main 2c78026 (left checked out by mainalone.sh): layered test with the fix, 4 Mesas, validation on; then with today's 32026 driver change reverted as a control for the rest of the file
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/noskip; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
while ! grep -qE '^done|FAIL|DIRTY' $O/mainalone.txt; do sleep 5; done
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git log --oneline -1; git apply /home/user/claude-context/data/layered2x/fix.diff || { echo APPLY FAIL; exit 1; }
nice ninja -C build tests/agc_driver_layered_array_color_draw_tests > $O/la.log 2>&1 || { echo BUILD FAIL; grep -m3 error: $O/la.log; git checkout -q -- core; exit 1; }
export ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_OVERRIDE_CPU_CAPS=avx VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json main:$S/lvp_main_icd.json; do n=${p%%:*}; o=$O/la_$n.log; VK_ICD_FILENAMES=${p#*:} timeout 200 build/tests/agc_driver_layered_array_color_draw_tests > $o 2>&1; echo "$n exit=$? VUID=$(grep -c VUID- $o) skips=$(grep -c 'lacks two-sample' $o) | $(grep 'tile clear against draw' $o) | $(grep -vE '^\[' $o | tail -1 | cut -c1-140)"; done
python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1; git checkout -q -- core; echo done
