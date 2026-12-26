#!/bin/bash
# PR 4 on today's main: every test of the recorder program on two Mesas with the validation layer, a control, conventions; pushes only if all pass
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/p4; cd /home/user/proto-denorm || exit 1; B=build; BR=topic/agc-draw-snapshot-epoch-zero
export GALLIUM_OVERRIDE_CPU_CAPS=avx ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer
[ "$(git branch --show-current)" = $BR ] && [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP tree; exit 1; }
git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cmake.log 2>&1 || { echo STOP cmake; exit 1; }
R=$(ctest --test-dir $B --show-only=json-v1 | python3 -c "import json,sys; print('^('+'|'.join(t['name'] for t in json.load(sys.stdin)['tests'] if any('agc_driver_recorder_tests' in a for a in t.get('command',[])))+')\$')")
T=$(python3 $S/agc_targets.py $B "$R" 2>$O/tn.txt); cat $O/tn.txt | cut -c1-200; nice ninja -j4 -C $B $T > $O/b.log 2>&1 || { echo STOP build; grep -A3 -E '^FAILED| error:' $O/b.log | head; exit 1; }
echo "built $(date -u +%H:%M) $(git rev-parse --short=11 HEAD)"; fail=0
for m in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json; do n=${m%%:*}; o=$O/t_$n.log; VK_ICD_FILENAMES=${m#*:} ctest --test-dir $B -R "$R" -j4 --timeout 300 -V > $o 2>&1
  echo "$n: pass=$(grep -cE ' Passed ' $o) skip=$(grep -cE '\*\*\*Skipped' $o) bad=$(grep -cE '\*\*\*(Failed|Exception|Timeout|Not Run)|\*\*\*[A-Z].*[Ff]ail' $o) VUID=$(grep -c VUID- $o) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation"' $o)"; grep -E '\*\*\*(Failed|Exception|Timeout|Not Run)' $o | cut -c1-120 | head -8; grep -q ', 0 tests failed' $o && ! grep -q VUID- $o || fail=1; done
F=core/libs/prx/libSceAgcDriver/Graphics/src/ShaderResources.cpp; git show upstream/main:$F > $F; git diff --quiet HEAD -- $F && echo "CONTROL SAME AS OURS"; nice ninja -j4 -C $B $T > $O/bc.log 2>&1 || { echo control build failed; fail=1; }
for m in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json; do VK_ICD_FILENAMES=${m#*:} ctest --test-dir $B -R '^agc_draw_snapshot_epoch(_no_collect_memo)?$' --timeout 300 --output-on-failure > $O/c_${m%%:*}.log 2>&1; echo "control (main's line) ${m%%:*}: $(grep -E 'Test +#' $O/c_${m%%:*}.log | sed -E 's/ +\.+ */ /;s/^.*: //' | tr '\n' ';') $(grep -m1 -E 'reused|copied' $O/c_${m%%:*}.log | cut -c1-150)"; grep -q 'no_collect_memo.*Passed' $O/c_${m%%:*}.log && { echo "CONTROL DID NOT FAIL"; fail=1; }; done
git checkout -q HEAD -- $F; touch $F; c=$(python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1); echo "conventions: $c"; echo "$c" | grep -q 'All conventions checks passed' || fail=1
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; fail=1; }
[ $fail = 0 ] && { timeout 900 git push -q origin HEAD:$BR 2>&1 | grep -v '^remote'; git fetch -q origin; echo "PUSHED $(git rev-parse --short=11 origin/$BR)"; } || echo "NOT PUSHED"
echo "P4 FINISHED $(date -u +%H:%M)"
