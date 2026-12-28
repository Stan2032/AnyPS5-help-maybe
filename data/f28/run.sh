#!/bin/bash
# after the slowdown re-test: PR 33737's new head, layer on, three Mesas at once; then the driver line put back must fail the new test; then the #28866 update
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/f28; B=build; cd /home/user/proto-denorm || exit 1
until grep -qE 'H28 FINISHED|^STOP' $S/h28b/out.txt; do sleep 5; done; sleep 2
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
R='^agc_(driver_recorder|draw_snapshot.*|draw_input.*|owned_.*|draw_inputs_.*|untracked_forget|idle_publish_wait|recorder_.*)$'; N='^agc_draw_snapshot_epoch(_no_collect_memo)?$'
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
b(){ cmake -S . -B $B > $O/cm_$1.log 2>&1; nice ninja -C $B $(python3 $S/agc_targets.py $B "$2" 2>/dev/null) > $O/b_$1.log 2>&1 || { echo "STOP build $1"; grep -m2 error: $O/b_$1.log | cut -c1-200; exit 1; }; echo "built $1 $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"; }
t(){ L=$O/$1.$3.log; VK_ICD_FILENAMES=$2 ctest --test-dir $B -R "$4" -j1 --timeout 300 -V > $L 2>&1; python3 - "$L" "$1 $3" <<'PY'
import re,sys
s=open(sys.argv[1],errors='replace').read(); r=re.findall(r'Test +#\d+: (\S+) \.*\s*(\*\*\*\w+|\s*Passed)',s)
g=lambda k:sorted(n for n,x in r if k in x); bad=sorted(n for n,x in r if 'Passed' not in x and 'Skipped' not in x)
print(sys.argv[2],f"tests={len(r)} pass={len(g('Passed'))} skip={len(g('Skipped'))} {g('Skipped')} fail={len(bad)} {bad} | VUID={s.count('VUID-')} layer={s.count('Insert instance layer \"VK_LAYER_KHRONOS_validation')} notfound={s.count('was not found but was requested')}")
PY
}
all(){ for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json; do t $1 ${p#*:} ${p%%:*} "$2" & done; wait; }
git checkout -q --detach 7677698fda0; git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
b change "$R"; all change "$R"
git checkout -q upstream/main -- core/libs/prx/libSceAgcDriver/Graphics/src/ShaderResources.cpp; b control '^agc_draw_snapshot_epoch'; all control '^agc_draw_snapshot_epoch'
git checkout -q -f --detach 7677698fda0; python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1
git checkout -q -f --detach upstream/main; git status --short --ignore-submodules | grep -v '^??'; echo "F737 FINISHED $(date -u +%H:%M)"
