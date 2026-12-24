#!/bin/bash
# all graphics tests without the agc_ prefix, on main + 10 branches; anything that fails is repeated on plain main
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1; B=build-spvt; O=$S/c4
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1
RX="^($(tr '\n' '|' < $S/pr5/uncovered.txt | sed 's/|$//')|shader_.*|ir_.*|spirv_.*|descriptor_layout_limits|.*bda.*|.*scalar.*)\$"; RX2="^($(tr '\n' '|' < $S/pr5/uncovered.txt | sed 's/|$//')|shader_[a-z0-9_]*|ir_[a-z_]*|spirv_[a-z_]*|descriptor_layout_limits)\$"
b(){ git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cmake.log 2>&1 || { echo "STOP cmake"; exit 1; }; T=$(python3 $S/agc_targets.py $B "$1" 2>/dev/null); nice ninja -j4 -C $B $T > $O/b_$2.log 2>&1 || { echo "STOP build $2"; grep -A3 -E '^FAILED| error:' $O/b_$2.log | head; exit 1; }; nice ninja -C $B $T > $O/b2.log 2>&1; echo "$2 $(git rev-parse --short=11 HEAD): steps left $(grep -cE 'Building|Linking' $O/b2.log)"; }
r(){ L=$O/r_$2_$3.log; VK_ICD_FILENAMES=$4 ctest --test-dir $B -R "$1" -j4 --timeout 300 --output-on-failure > $L 2>&1; echo "$2 $3: pass=$(grep -cE ' Passed ' $L) skip=$(grep -cE '\*\*\*Skipped' $L) fail=$(sed -n '/The following tests FAILED/,$p' $L | grep -cE '^\s+[0-9]+ - ')"; sed -n '/The following tests FAILED/,$p' $L | grep -E '^\s+[0-9]+ - '; }
b "$RX2" ours; r "$RX2" ours 2608 $S/lvp2608_icd.json; r "$RX2" ours 2528 /usr/share/vulkan/icd.d/lvp_icd.json
F=$(cat $O/r_ours_*.log | sed -n '/The following tests FAILED/,$p' | grep -oE '^\s+[0-9]+ - [a-z0-9_]+' | awk '{print $3}' | sort -u | tr '\n' '|' | sed 's/|$//')
if [ -n "$F" ]; then git checkout -q --detach upstream/main; b "^($F)\$" main; r "^($F)\$" main 2608 $S/lvp2608_icd.json; git checkout -q local/combined4; fi
echo "C4 FINISHED $(date -u +%H:%M)"
