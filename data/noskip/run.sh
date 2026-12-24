#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/noskip; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
while ! grep -qE '^done|FAIL|DIRTY' $S/sweep24b.txt; do sleep 5; done; grep -q '^done' $S/sweep24b.txt || { echo "sweep did not finish"; exit 1; }
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
python3 $O/patch.py || { git checkout -q -- core; exit 1; }
R='^agc_(driver_)?(mesh|viewport_index|coherent_atomic|global_atomic_csub|host_write_shadowed_unit|flat_apertures|image_table_mesh)'
T=$(ctest --test-dir build -N -V -R "$R" | grep -oE 'Test command: [^ ]+' | sed 's|.*/build/||; s|"||g' | sort -u | tr '\n' ' '); echo "programs $(echo $T | wc -w), tests $(ctest --test-dir build -N -R "$R" | tail -1)"
nice ninja -C build $T > $O/build.log 2>&1 || { echo BUILD FAIL; grep -m5 error: $O/build.log; git checkout -q -- core; exit 1; }
git checkout -q -- core; echo "built $(date -u +%H:%M)"
export PROBE_NOSKIP=1 ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_OVERRIDE_CPU_CAPS=avx VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json main:$S/lvp_main_icd.json; do n=${p%%:*}; o=$O/t_$n.log
 VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$R" -j4 --timeout 120 -V > $o 2>&1
 echo "== $n: PASSED=$(grep -cE ' Passed ' $o) SKIPPED=$(grep -cE '\*\*\*Skipped' $o) VUID=$(grep -c VUID- $o)"; grep -E '\*\*\*(Failed|Exception|Timeout|Not Run)' $o | sed 's/^ *[0-9]*\/[0-9]* //' | cut -c1-120; done
echo done
