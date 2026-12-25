#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/race5; cd /home/user/proto-denorm || exit 1; B=build-spvt
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json
nice ninja -j4 -C $B $(cat $O/targets) > $O/b.log 2>&1 || { echo "STOP build"; grep -m4 error: $O/b.log; exit 1; }; echo "built $(date -u +%H:%M)"
RX="^($(tr '\n' '|' < $O/names | sed 's/|$//'))\$"
for e in RACE=on APS5_NO_IDLE_STORE=1; do env $e ctest --test-dir $B -R "$RX" -j4 --timeout 120 --output-on-failure > $O/t_$e.log 2>&1
 sed -n '/The following tests FAILED/,$p' $O/t_$e.log | grep -E '^\s+[0-9]+ - ' | awk '{print $3,$4}' | sort > $O/f_$e; echo "$e: pass=$(grep -c ' Passed ' $O/t_$e.log) skip=$(grep -c '\*\*\*Skipped' $O/t_$e.log) fail=$(wc -l < $O/f_$e)"; done
echo "fail with the race on only:"; comm -23 <(cut -d' ' -f1 $O/f_RACE=on) <(cut -d' ' -f1 "$O/f_APS5_NO_IDLE_STORE=1"); echo "fail with the switch:"; cat "$O/f_APS5_NO_IDLE_STORE=1"; echo "RACE5 FINISHED $(date -u +%H:%M)"
