#!/bin/bash
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/e27; cd /home/user/proto-denorm || exit 1; B=build-spvt
for i in 1 2 3; do timeout 1500 git fetch --no-tags -q upstream main && break; done; echo "fetch $? main $(git rev-parse --short=11 upstream/main)"; M=$(git rev-parse upstream/main); echo $M > $O/main
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
R='^agc_(driver_recorder|draw_snapshot.*|draw_input.*|owned_.*|draw_inputs_.*|untracked_forget|idle_publish_wait|recorder_.*)$'; N='^agc_draw_snapshot_epoch(_no_collect_memo)?$'
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
b() { git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cm.log 2>&1 || { echo CMAKE FAIL; return 1; }; T=$(python3 $S/agc_targets.py $B "$R" 2>/dev/null); nice ninja -j4 -C $B $T > $O/b.log 2>&1 || { echo "BUILD FAIL $(grep -m1 ' error: ' $O/b.log | cut -c1-200)"; return 1; }; echo "$1 built $(date -u +%H:%M)"; }
t() { for p in /usr/share/vulkan/icd.d/lvp_icd.json $S/lvp2608_icd.json $S/lvp2626_icd.json; do n=$(basename $p .json); L=$O/$1.$n.log; VK_ICD_FILENAMES=$p ctest --test-dir $B -R "$2" -j3 --timeout 300 --output-on-failure -V > $L 2>&1; echo "  $1 $n: pass=$(grep -cE 'Test +#.* Passed ' $L) skip=$(grep -cE 'Test +#.*\*\*\*Skipped' $L) VUID=$(grep -c 'VUID-' $L) fail: $(grep -E 'Test +#.*\*\*\*(Failed|Timeout|Exception|Not Run)' $L | grep -oE 'agc_[a-z0-9_]+' | sort -u | tr '\n' ' ')"; done; }
git checkout -q --detach $M && git merge -q --no-edit origin/topic/agc-draw-snapshot-epoch-zero >/dev/null 2>&1 || { echo MERGE FAIL; exit 1; }
b change && t change "$R" && for i in 1 2 3; do t repeat$i "$N"; done
F=core/libs/prx/libSceAgcDriver/Graphics/src/ShaderResources.cpp; sed -i 's/else if (!owned \&\& stamp\[1\] != 0) recorder\.NoteUnwrittenDrawSnapshot/else if (!owned \&\& (!uploaded || stamp[1] != 0)) recorder.NoteUnwrittenDrawSnapshot/' $F; echo "control diff vs main in the driver: $(git diff $M -- core/libs/prx/libSceAgcDriver/Graphics | wc -l) lines"
b control && t control "$R"; grep -hoE 'a draw snapshot does not hold[^"]*' $O/control.*.log | sort | uniq -c | head -3
git checkout -q -- $F; echo "PR4 FINISHED $(date -u +%H:%M)"
