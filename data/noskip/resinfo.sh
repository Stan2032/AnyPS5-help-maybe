#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/noskip; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
while ! grep -qE '^done|FAIL|DIRTY|did not finish' $O/out.txt; do sleep 5; done
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
export ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_OVERRIDE_CPU_CAPS=avx VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
t(){ nice ninja -C build tests/agc_driver_image_resinfo_dimension_tests > $O/ri_$1.log 2>&1 || { echo "$1 BUILD FAIL"; return; }
 for p in 26.0.8:$S/lvp2608_icd.json: 26.2.6:$S/lvp2626_icd.json: 26.2.6-ext-off:$S/lvp2626_icd.json:1 main:$S/lvp_main_icd.json:; do IFS=: read -r n icd off <<< "$p"; o=$O/ri_$1_$n.log; env ${off:+APS5_NO_IMAGE_VIEW_MIN_LOD=1} VK_ICD_FILENAMES=$icd timeout 200 build/tests/agc_driver_image_resinfo_dimension_tests > $o 2>&1; echo "$1 $n exit=$? VUID=$(grep -c VUID- $o) minlod_skips=$(grep -c 'lacks a minimum LOD clamp' $o) | $(grep -vE '^\[' $o | tail -1 | cut -c1-120)"; done; }
t without; git apply /home/user/claude-context/data/resinfo/fix.diff || { echo APPLY FAIL; exit 1; }; t with; python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1; git checkout -q -- core; echo done
