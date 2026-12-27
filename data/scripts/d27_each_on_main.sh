#!/bin/bash
# today's main, then each change merged onto it on its own
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/d27; cd /home/user/proto-denorm || exit 1; B=build-spvt; M=$(git rev-parse upstream/main)
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer
KO='^agc_(driver_draw_allocations|recorder_kept_bytes|driver_storage_cache.*|driver_recorder)$'
P4='^agc_(driver_recorder|draw_snapshot.*|draw_input.*|owned_.*|draw_inputs_.*|untracked_forget|idle_publish_wait|recorder_.*)$'
LT='^agc_(driver_waterfall.*|driver_image_table.*|shader_memory.*|shader_cache.*|driver_lane.*)$'
prep() { # name, branch or -
 [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
 git checkout -q --detach $M || exit 1; [ "$2" = - ] || git merge -q --no-edit $2 > /dev/null 2>&1 || { echo "$1 MERGE FAIL"; git merge --abort; return 1; }
 git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/$1.cmake 2>&1 || { echo "$1 CMAKE FAIL"; return 1; }
 T=$(python3 $S/agc_targets.py $B "$3" 2>/dev/null); nice ninja -j4 -C $B $T agc_shader_replay > $O/$1.build 2>&1 || { echo "$1 BUILD FAIL $(grep -m1 ' error: ' $O/$1.build | cut -c1-200)"; return 1; }
 echo "$1 $(git rev-parse --short=11 HEAD) built $(date -u +%H:%M)"; }
t() { # name, regex, icd, layer
 local n=$(basename $3 .json) L; L=$O/$1.$n.log; local x=(); [ "$4" = layer ] && x=(VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation)
 env VK_ICD_FILENAMES=$3 "${x[@]}" ctest --test-dir $B -R "$2" -j3 --timeout 300 --output-on-failure -V > $L 2>&1
 echo "  $n $4: pass=$(grep -cE 'Test +#.* Passed ' $L) skip=$(grep -cE 'Test +#.*\*\*\*Skipped' $L) VUID=$(grep -c 'VUID-' $L) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation"' $L) fail: $(grep -E 'Test +#.*\*\*\*(Failed|Timeout|Exception|Not Run)' $L | grep -oE 'agc_[a-z0-9_]+' | sort -u | tr '\n' ' ')"; }
A=/usr/share/vulkan/icd.d/lvp_icd.json; C=$S/lvp2608_icd.json; D=$S/lvp2626_icd.json
prep main - "$KO|$P4|$LT" || exit 1; for i in $A $C $D; do t main-ko "$KO" $i; done; t main-p4 "$P4" $C layer; t main-lt "$LT" $C
prep kept origin/fix/agc-kept-owner-lookup "$KO" && for i in $A $C $D; do t kept-ko "$KO" $i; done && t kept-layer "$KO" $C layer
prep pr4 origin/topic/agc-draw-snapshot-epoch-zero "$P4" && for i in $A $C; do t pr4-p4 "$P4" $i layer; done
for x in "28866 origin/topic/shader-lane-table-observed-loads" "pr9 origin/topic/shader-lane-table-nested-join"; do set -- $x
 prep $1 $2 "$LT" || continue; for i in $A $C; do t $1-lt "$LT" $i layer; done
 for r in $S/req28515/in/shader_217207ec00_failed.req $S/reqwdl/in/shader_e001c80100.prepare.req; do echo "  $(basename $r | cut -c1-20) $(timeout 600 $B/core/libs/prx/libSceAgcDriver/agc_shader_replay --prepare $r 2>&1 | grep -E '^  (prepared|resource analysis)' | head -1 | cut -c1-120)"; done
done
git checkout -q --detach $M; echo "D27 FINISHED $(date -u +%H:%M)"
