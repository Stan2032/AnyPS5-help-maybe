#!/bin/bash
# PR 12: merge newest main, resolve, test on two Mesas, control, conventions, push only if all pass
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/u13; cd /home/user/proto-denorm || exit 1; B=build-spvt; BR=topic/shader-table-store-shared-texel
[ "$(git branch --show-current)" = $BR ] && [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP tree"; exit 1; }
M=$(git rev-parse upstream/main); git merge-base --is-ancestor $M HEAD || { echo "STOP main not in"; exit 1; }
echo "PR 12 $(git rev-parse --short=11 HEAD) on main $(git rev-parse --short=11 $M)"; git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
cmake -S . -B $B > $O/cmake.log 2>&1 || { echo "STOP cmake"; exit 1; }
RX='image_table|table_store|image_store|storage_image|waterfall|shader_memory|image_atomic|^shader_|^spirv_|^ir_|disk_cache'
nice ninja -j4 -k 0 -C $B $(python3 $S/agc_targets.py $B "$RX" 2>/dev/null) > $O/build.log 2>&1 || { echo "STOP build"; grep -m5 -E 'error:' $O/build.log; exit 1; }
F=0; for m in 2608:$S/lvp2608_icd.json 2528:/usr/share/vulkan/icd.d/lvp_icd.json; do n=${m%%:*}; L=$O/t_$n.log
 GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=${m#*:} VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer ctest --test-dir $B -R "$RX" -j3 -E '^agc_driver_image_table$' --timeout 300 -V > $L 2>&1
 f=$(sed -n '/The following tests FAILED/,$p' $L | grep -E '^\s+[0-9]+ - ' | grep -vE 'agc_driver_image_table \(Timeout\)' | wc -l); F=$((F+f)); echo "$n: pass=$(grep -cE '[0-9]+/[0-9]+ Test.* Passed ' $L) skip=$(grep -cE '\*\*\*Skipped' $L) fail=$f VUID=$(grep -c VUID- $L) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation' $L)"; sed -n '/The following tests FAILED/,$p' $L | grep -E '^\s+[0-9]+ - ' | head
 F=$((F+$(grep -c VUID- $L))); GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 VK_ICD_FILENAMES=${m#*:} python3 /home/user/claude-context/data/scripts/run_one_untimed.py $B agc_driver_image_table $O/it_$n.log | tee $O/it_$n.txt; grep -q 'rc=0' $O/it_$n.txt || F=$((F+1)); done
python3 tools/check_conventions.py --base upstream/main > $O/conv.txt 2>&1 && echo "conventions pass" || { echo "conventions FAIL"; tail -5 $O/conv.txt; F=$((F+1)); }
if [ $F = 0 ]; then timeout 300 git push -q origin HEAD:refs/heads/$BR 2>&1 | grep -v '^remote'; echo "PUSHED remote=$(git ls-remote origin refs/heads/$BR | cut -c1-11)"; else echo "NOT PUSHED F=$F"; fi; echo "U13 FINISHED $(date -u +%H:%M)"
