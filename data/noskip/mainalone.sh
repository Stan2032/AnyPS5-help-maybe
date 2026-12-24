#!/bin/bash
# main 2c78026 alone: the sweep's new failures, on 3 Mesas; storage_read_during_idle_store also under load
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/noskip
while ! grep -qE '^done|FAIL|DIRTY' $O/resinfo.txt; do sleep 5; done
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git checkout -q --detach 2c78026c6ad; git log --oneline -1; cmake -S . -B build > $O/ma_cmake.log 2>&1 || { echo CMAKE FAIL; exit 1; }
R='^agc_driver_(layered_array_color_draw|storage_read_during_idle_store|split_table_call_run_bindless|image_resinfo_dimension)$'
nice ninja -C build $(ctest --test-dir build -N -V -R "$R" | grep -oE 'Test command: [^ ]+' | sed 's|.*/build/||; s|"||g' | sort -u) > $O/ma_build.log 2>&1 || { echo BUILD FAIL; exit 1; }
export ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_OVERRIDE_CPU_CAPS=avx
for p in 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json main:$S/lvp_main_icd.json; do n=${p%%:*}; VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$R" -j2 --timeout 200 -V > $O/ma_$n.log 2>&1; echo "== $n"; grep -E '^ *[0-9]/4 Test' $O/ma_$n.log | cut -c1-110; grep -E "sample count|minimum LOD clamp" $O/ma_$n.log | cut -c1-200; done
B=build/tests/agc_driver_storage_read_during_idle_store_tests
for icd in lvp2608 lvp2626; do f=0; for i in $(seq 1 10); do pids=""; for j in 1 2 3 4 5 6; do VK_ICD_FILENAMES=$S/${icd}_icd.json timeout 200 $B > $O/ma_race_${icd}_$j.log 2>&1 & pids="$pids $!"; done; for q in $pids; do wait $q || { f=$((f+1)); cp $O/ma_race_${icd}_*.log $O/keep/ 2>/dev/null; }; done; done; echo "idle_store on main, 6 at a time, $icd: $f of 60 failed"; done
echo done
