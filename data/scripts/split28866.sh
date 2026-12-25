#!/bin/bash
# 28866: our pixel lane cases in their own ctest entries; time, two Mesas, layer, conventions; commit+push if green; then PR 9
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/split; cd /home/user/proto-denorm || exit 1; B=build-spvt; L=topic/shader-lane-table-observed-loads; P=topic/shader-lane-table-nested-join
[ "$(git status --short --ignore-submodules | grep -vc '^??')" = 2 ] || { echo "STOP unexpected changes"; exit 1; }
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1
T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0125gxvaRgLMwjs53eqvUzya"
bld(){ cmake -S . -B $B > $O/cm_$1.log 2>&1 || { echo "STOP cmake $1"; exit 1; }; nice ninja -j4 -C $B $(python3 $S/agc_targets.py $B 'image_table|waterfall|sampler_table|pointer_.*_table' 2>/dev/null) > $O/b_$1.log 2>&1 || { echo "STOP build $1"; grep -m3 error: $O/b_$1.log; exit 1; }; }
F=0; tst(){ for m in 2608:$S/lvp2608_icd.json 2528:/usr/share/vulkan/icd.d/lvp_icd.json; do n=${m%%:*}; K=$O/t_$1_$n.log
 VK_ICD_FILENAMES=${m#*:} VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer ctest --test-dir $B -R 'image_table|waterfall|sampler_table|pointer_.*_table' -E '^agc_driver_image_table$' -j3 --timeout 300 -V > $K 2>&1
 f=$(sed -n '/The following tests FAILED/,$p' $K | grep -cE '^\s+[0-9]+ - '); F=$((F+f+$(grep -c VUID- $K))); echo "$1 $n: pass=$(grep -cE '[0-9]+/[0-9]+ Test.* Passed ' $K) skip=$(grep -cE '\*\*\*Skipped' $K) fail=$f VUID=$(grep -c VUID- $K) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation' $K)"; sed -n '/The following tests FAILED/,$p' $K | grep -E '^\s+[0-9]+ - ' | head
 for t in agc_driver_image_table agc_driver_image_table_pixel_lanes; do for i in 1 2; do r=$(VK_ICD_FILENAMES=${m#*:} python3 $S/itime/one.py $B $t $O/o_$1_${n}_$t.log); echo "$1 $n $t #$i $r load=$(cut -d' ' -f1 /proc/loadavg)"; [[ $r == *rc=0* ]] || F=$((F+1)); done; done; done; }
bld 28866; tst 28866; echo "lane lines: $(grep -c 'lane table: .*passed' $O/o_28866_2608_agc_driver_image_table_pixel_lanes.log)"
python3 tools/check_conventions.py --base upstream/main > $O/conv.txt 2>&1 && echo "conventions pass" || { echo "conventions FAIL"; tail -4 $O/conv.txt; F=$((F+1)); }
[ $F = 0 ] || { echo "NOT PUSHED F=$F"; exit 1; }
git commit -qam "test(agc): run the per-lane pixel table cases as their own test

They took agc_driver_image_table past its 30 s limit.

$T" || exit 1
timeout 300 git push -q origin HEAD:refs/heads/$L 2>&1 | grep -v '^remote'; echo "PUSHED 28866 $(git ls-remote origin refs/heads/$L | cut -c1-11)"
git checkout -q -B $P origin/$P && git merge -q --no-edit -m "Merge $L into $P

$T" $L >/dev/null 2>&1 || { echo "STOP merge pr9"; git merge --abort; exit 1; }
git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; bld pr9; tst pr9; python3 tools/check_conventions.py --base upstream/main > $O/conv9.txt 2>&1 || F=1
[ $F = 0 ] && { timeout 300 git push -q origin HEAD:refs/heads/$P 2>&1 | grep -v '^remote'; echo "PUSHED pr9 $(git ls-remote origin refs/heads/$P | cut -c1-11)"; } || echo "PR9 NOT PUSHED F=$F"; echo "SPLIT FINISHED $(date -u +%H:%M)"
