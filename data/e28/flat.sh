#!/bin/bash
# flat branch on main $M: all agc_driver_flat_aperture* on three Mesas with the layer; control 1 = allowBdaLookupUnroll off, control 2 = the wave-LDS bounds fix reverted is not repeated here
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/e28; cd /home/user/proto-denorm || exit 1; B=build-spvt; M=$(cat $O/main)
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
R='^agc_driver_flat_aperture'
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
b() { cmake -S . -B $B > $O/cm.log 2>&1 || { echo CMAKE FAIL; exit 1; }; nice ninja -j4 -C $B $(python3 $S/agc_targets.py $B "$R" 2>/dev/null) > $O/b.log 2>&1 || { echo "BUILD FAIL $(grep -m1 ' error: ' $O/b.log | cut -c1-200)"; exit 1; }; }
t() { for p in /usr/share/vulkan/icd.d/lvp_icd.json $S/lvp2608_icd.json $S/lvp2626_icd.json; do n=$(basename $p .json); L=$O/flat_$1.$n.log; VK_ICD_FILENAMES=$p ctest --test-dir $B -R "$R" -j3 --timeout 300 --output-on-failure -V > $L 2>&1; echo "  $1 $n: pass=$(grep -cE 'Test +#.* Passed ' $L) skip=$(grep -cE 'Test +#.*\*\*\*Skipped' $L) VUID=$(grep -c 'VUID-' $L) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation"' $L) fail: $(grep -E 'Test +#.*\*\*\*(Failed|Timeout|Exception|Not Run)' $L | grep -oE 'agc_[a-z0-9_]+' | sort -u | tr '\n' ' ')"; done; }
git checkout -q --detach $M; b; t main
git merge -q --no-edit origin/fix/agc-flat-lds-bounds-run-on-lavapipe >/dev/null 2>&1 || { echo MERGE FAIL; exit 1; }
b; t change
F=core/libs/prx/libSceAgcDriver/Execution/src/VulkanDevice.cpp; sed -i 's/target.allowBdaLookupUnroll = state->driverId == VK_DRIVER_ID_MESA_LLVMPIPE;/target.allowBdaLookupUnroll = false;/' $F; git diff --quiet -- $F && echo "CONTROL NOT APPLIED"; b; t control; git checkout -q -- $F
echo "FLAT FINISHED $(date -u +%H:%M)"
