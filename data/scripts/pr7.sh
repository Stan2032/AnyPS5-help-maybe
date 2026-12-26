#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/p7; cd /home/user/proto-denorm || exit 1; B=build-spvt
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer
icd(){ [ $1 = lvp2528 ] && echo /usr/share/vulkan/icd.d/lvp_icd.json || echo $S/$1_icd.json; }
D='^agc_.*(depth|d16|htile|stencil).*$'; R='^(agc_driver_copy_surface_bytes|agc_driver_copy_surface_bytes_no_alias|agc_driver_storage_file_write|agc_driver_store_pending_identity)$'; Q='^agc_driver_draw_recipe_buffers.*$'
bld(){ git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cm.log 2>&1 || { echo "STOP cmake"; exit 1; }; nice ninja -j4 -C $B $(python3 $S/agc_targets.py $B "$1" 2>/dev/null) > $O/b.log 2>&1 || { echo "STOP build"; grep -m3 error: $O/b.log; exit 1; }; echo "$2 $(git rev-parse --short=11 HEAD) built $(date -u +%H:%M)"; }
t(){ VK_ICD_FILENAMES=$(icd $2) ctest --test-dir $B -R "$3" -j4 --timeout 300 --output-on-failure -V $4 $5 > $O/t_$1_$2.log 2>&1; L=$O/t_$1_$2.log; echo "  $1 $2: pass=$(grep -cE ' Passed ' $L) skip=$(grep -c '\*\*\*Skipped' $L) fail=$(grep -cE '\*\*\*(Failed|Timeout|Exception)' $L) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation"' $L) missing=$(grep -c 'was not found but was requested' $L) VUID=$(grep -c 'VUID-' $L) $(sed -n '/The following tests FAILED/,$p' $L | grep -E '^\s+[0-9]+ - ' | awk '{print $3}' | tr '\n' ' ')"; }
git checkout -q --detach upstream/main; git merge -q --no-edit origin/fix/agc-depth-convert-sticky-bit || { echo "STOP merge"; exit 1; }
bld "$D|$Q" pr7; for m in lvp2528 lvp2608 lvp2626 lvp_main; do t pr7 $m "$D"; done
python3 tools/check_conventions.py --base upstream/main > $O/conv.txt 2>&1 && echo "  pr7 conventions pass" || tail -3 $O/conv.txt; python3 tools/debt_fold.py --check > $O/debt.txt 2>&1 && echo "  pr7 debt_fold pass" || tail -3 $O/debt.txt
git checkout -q --detach upstream/main; bld "$D|$Q" main; for m in lvp2528 lvp2608 lvp2626 lvp_main; do t main $m "$D"; done
for i in 1 2 3 4 5 6; do yes > /dev/null & Y="$Y $!"; done; t main_recipe_load lvp2608 "$Q" --repeat until-fail:30; kill $Y
git checkout -q --detach local/race-trim; bld "$R" race; for m in lvp2608 lvp2626; do t race $m "$R" --repeat until-fail:10; done; python3 tools/check_conventions.py --base upstream/main > $O/conv2.txt 2>&1 && echo "  race conventions pass" || tail -3 $O/conv2.txt
git checkout -q --detach upstream/main; echo "P7 FINISHED $(date -u +%H:%M)"
