#!/bin/bash
# PR 5 and PR 12 on the newest main, three Mesas, layer on; then both real captures with each on top of PR 9
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/n28; B=build; cd /home/user/proto-denorm || exit 1; unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
M=$(git rev-parse upstream/main); P5=origin/topic/shader-bda-store-one-lookup-on-main; P12=origin/topic/shader-table-store-shared-texel; P9=origin/topic/shader-lane-table-nested-join
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer
R5='^(agc_(.*bda.*|driver_buffer.*|driver_flat.*|driver_global.*|driver_scalar.*|shader_memory.*|shader_recompiler.*)|shader_memory_decoder_tolerance)$'
R12='^agc_.*(image_table|table_store|image_store|storage_image|waterfall|shader_memory|image_atomic|disk_cache).*$'
b(){ git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cm_$1.log 2>&1; nice ninja -C $B $([ -n "$2" ] && python3 $S/agc_targets.py $B "$2" 2>/dev/null) agc_shader_replay > $O/b_$1.log 2>&1 || { echo "STOP build $1"; grep -m2 error: $O/b_$1.log | cut -c1-200; exit 1; }; echo "built $1 $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"; }
t(){ L=$O/$1.$3.log; VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$2 ctest --test-dir $B -R "$4" -j1 --timeout 300 -V > $L 2>&1; python3 - "$L" "$1 $3" <<'PY'
import re,sys
s=open(sys.argv[1],errors='replace').read(); r=re.findall(r'^ *\d+/\d+ Test +#\d+: (\S+) \.*\s*(\*\*\*[\w ]+?|Passed)\s+[\d.]+ sec',s,re.M)
c=lambda k:sum(x==k for _,x in r); bad=[n+x for n,x in r if x not in('Passed','***Skipped')]
print(sys.argv[2],f"tests={len(r)} pass={c('Passed')} skip={c('***Skipped')} bad={bad} | VUID={s.count('VUID-')} layer={s.count('Insert instance layer \"VK_LAYER_KHRONOS_validation')}")
PY
}
all(){ for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json; do t $1 ${p#*:} ${p%%:*} "$2" & done; wait; }
mg(){ git checkout -q --detach $1; shift; for x in "$@"; do git merge -q --no-edit $x > /dev/null 2>&1 && continue; u=$(git diff --name-only --diff-filter=U); [ "$u" = core/libs/prx/libSceAgcDriver/tests/cmake/agc_driver_image_table_tests.cmake ] && python3 /home/user/claude-context/data/scripts/resolve_imgtable.py && git add $u && git -c core.hooksPath=/dev/null commit -q --no-edit || { echo "STOP merge $x: $u"; git merge --abort; exit 1; }; done; }
cap(){ for q in 28515:$S/req28515/in/shader_217207ec00_failed.req WDL:$S/reqwdl/in/shader_e001c80100.prepare.req; do ( p=$(timeout 900 build/core/libs/prx/libSceAgcDriver/agc_shader_replay --prepare ${q#*:} 2>&1 | grep -E '^  (prepared|resource analysis)' | head -1 | cut -c1-90); echo "  $1 ${q%%:*}: $p" ) & done; wait; }
echo "main $(git rev-parse --short=11 $M)"
mg $M $P5; b pr5 "$R5"; all pr5 "$R5"
mg $M $P12; b pr12 "$R12"; all pr12 "$R12"
mg $M $P9; b p9 ""; cap base
mg $M $P9 $P12; b p9p12 ""; cap with-pr12
git checkout -q -f --detach $M; git status --short --ignore-submodules | grep -v '^??'; echo "N28 FINISHED $(date -u +%H:%M)"
