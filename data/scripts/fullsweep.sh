#!/bin/bash
# full graphics sweep (agc_ and the rest) on main a3c2f25 + 8 branches, SPIRV_TOOLS=ON, 26.0.8; failures alone x3, then on plain main
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1; B=build-spvt; O=$S/c10
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json
RX="^(agc_.*|$(tr '\n' '|' < $S/pr5/uncovered.txt | sed 's/|$//')|shader_[a-z0-9_]*|ir_[a-z_]*|spirv_[a-z_]*|descriptor_layout_limits|scalar_[a-z0-9_]*|(buffer|global)_atomic_csub_translation)\$"
b(){ git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cmake.log 2>&1 || { echo "STOP cmake"; tail -3 $O/cmake.log; exit 1; }; T=$(python3 $S/agc_targets.py $B "$1" 2>/dev/null); nice ninja -j4 -k 0 -C $B $T > $O/b_$2.log 2>&1 || { echo "STOP build $2"; grep -A3 -E '^FAILED| error:' $O/b_$2.log | head; exit 1; }; nice ninja -C $B $T > $O/b2.log 2>&1; echo "$2 $(git rev-parse --short=11 HEAD) built $(date -u +%H:%M), programs $(echo $T | wc -w), steps left $(grep -cE 'Building|Linking' $O/b2.log)"; }
fl(){ sed -n '/The following tests FAILED/,$p' $1 | grep -E '^\s+[0-9]+ - ' | awk '{print $3}'; }
solo(){ for t in $(cat $O/failed); do r=""; for i in 1 2 3; do ctest --test-dir $B -R "^$t\$" --timeout 600 --output-on-failure > $O/solo_$1_$t.log 2>&1 && r="$r ok" || r="$r FAIL"; done; echo "  $1 $t:$r | $(grep -vE 'HostCpu|^\s*$|Start|Test project|ctest' $O/solo_$1_$t.log | sed -n 2,3p | cut -c1-140 | tr '\n' '~')"; done; }
d16(){ for m in lvp2608 lvp2626; do for t in agc_driver_d16_depth_copy agc_driver_image_resinfo_dimension agc_driver_layered_array_color_draw; do r=""; for i in 1 2 3; do VK_ICD_FILENAMES=$S/${m}_icd.json ctest --test-dir $B -R "^$t\$" --timeout 120 --output-on-failure > $O/x_$1_${m}_$t.log 2>&1; grep -q '\*\*\*Skipped' $O/x_$1_${m}_$t.log && r="$r skip" || { grep -q '100% tests passed' $O/x_$1_${m}_$t.log && r="$r ok" || r="$r FAIL"; }; done; echo "  $1 $m $t:$r"; done; done; }
b "$RX" ours
ctest --test-dir $B -R "$RX" -j4 --timeout 300 --output-on-failure > $O/run.log 2>&1
echo "sweep done $(date -u +%H:%M): pass=$(grep -cE ' Passed ' $O/run.log) skip=$(grep -cE '\*\*\*Skipped' $O/run.log) fail=$(fl $O/run.log | wc -l)"; fl $O/run.log > $O/failed
d16 ours; solo ours; git checkout -q --detach a3c2f257a44; b "^($(cat $O/failed | tr '\n' '|')agc_driver_d16_depth_copy|agc_driver_image_resinfo_dimension|agc_driver_layered_array_color_draw)\$" main; d16 main; solo main; git checkout -q local/combined10
echo "C10 FINISHED $(date -u +%H:%M)"
