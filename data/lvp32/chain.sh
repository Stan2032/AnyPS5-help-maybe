#!/bin/bash
# after the build: our areas on the 32-lane renderer (main+our changes), then #28866 and PR 9 at 32 and at 8 lanes
S=/tmp/claude-0/s/148478877255/scratchpad; O=$S/l32
until grep -qE 'L32 BUILD DONE|STOP|BUILD ERRORS' /tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/boo3145hd.output; do sleep 10; done
one() { # tree build width list name
  cd $1; ulimit -c 0; RX="^($(paste -sd'|' $4))\$"
  env LP_NATIVE_VECTOR_WIDTH=$3 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$S/mesa/lvp32l.json ctest --test-dir $2 -R "$RX" -j4 --timeout 500 -V > $O/$5.log 2>&1
  echo "$5 width=$3: pass=$(grep -cE ' Passed ' $O/$5.log) skip=$(grep -cE '^ *[0-9]+/[0-9]+ .*\*\*\*Skipped' $O/$5.log) fail=$(grep -cE '^ *[0-9]+/[0-9]+ .*\*\*\*(Failed|Exception|Timeout)' $O/$5.log) VUID=$(grep -c VUID- $O/$5.log) $(date -u +%H:%M)"
  grep -E '^ *[0-9]+/[0-9]+ .*\*\*\*(Failed|Exception|Timeout)' $O/$5.log | sed -E 's/ +Test *#[0-9]+: / /; s/\.\.+//' | cut -c1-120; }
for n in 28866 pr9; do [ -s $O/list_$n.txt ] || continue; for w in 1024 256; do one $S/w28866 build-$n $w $O/list_$n.txt ${n}_w$w; done; done
one $S/ts build-on 1024 $S/skips/area.txt area_w1024
echo "CHAIN DONE"
