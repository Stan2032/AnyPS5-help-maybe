#!/bin/bash
# header-check fix on the newest main: focused tests, main vs change, layer on, three Mesas at once; new contract alone on main must fail
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/h28b; cd /home/user/proto-denorm || exit 1; B=build; M=034e5fe0530; H=origin/fix/shader-bda-header-check-once
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
RX='^(agc_(.*bda.*|driver_buffer.*|driver_flat.*|driver_global.*|driver_scalar.*|shader_memory.*|shader_recompiler.*|driver_mesh.*|driver_tess.*|driver_geom.*|driver_vertex.*|driver_scratch.*|driver_split.*|driver_indirect.*)|shader_memory_decoder_tolerance)$'
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
b(){ cmake -S . -B $B > $O/cm_$1.log 2>&1; nice ninja -C $B $(python3 $S/agc_targets.py $B "$2" 2>/dev/null) > $O/b_$1.log 2>&1 || { echo "STOP build $1"; grep -m2 error: $O/b_$1.log | cut -c1-200; exit 1; }; }
t(){ L=$O/$1.$3.log; VK_ICD_FILENAMES=$2 ctest --test-dir $B -R "$RX" -j1 --timeout 300 -V > $L 2>&1; python3 - "$L" "$1 $3" <<'PY'
import re,sys
s=open(sys.argv[1],errors='replace').read(); r=re.findall(r'Test +#\d+: (\S+) \.*\s*(\*\*\*\w+|\s*Passed)',s)
g=lambda k:sorted(n for n,x in r if k in x)
bad=sorted(n for n,x in r if 'Passed' not in x and 'Skipped' not in x)
print(sys.argv[2],f"tests={len(r)} pass={len(g('Passed'))} skip={len(g('Skipped'))} fail={len(bad)} {' '.join(bad)} | VUID={s.count('VUID-')} layer={s.count('Insert instance layer \"VK_LAYER_KHRONOS_validation')} notfound={s.count('was not found but was requested')}")
PY
}
git checkout -q --detach $M; git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
for a in change main; do [ $a = main ] && git checkout -q --detach $M; [ $a = change ] && { git merge -q --no-edit $H > /dev/null 2>&1 || { echo STOP merge; exit 1; }; }
  b $a "$RX"; echo "built $a $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"
  for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json; do t $a ${p#*:} ${p%%:*} & done; wait; done
git merge -q --no-edit $H >/dev/null 2>&1; git checkout -q $M -- core/shader core/libs/prx/libSceAgcDriver/tests/BdaShader.cpp; b control '^agc_driver_bda_device$'; VK_ICD_FILENAMES=$S/lvp2608_icd.json ctest --test-dir $B -R '^agc_driver_bda_device$' -V > $O/control.log 2>&1; echo "contract without the fix: $(grep -E 'Test +#' $O/control.log | cut -c1-90) $(grep -oE 'a function called by the BDA lookups.{0,60}' $O/control.log | head -1)"
git checkout -q -f --detach $M; git status --short --ignore-submodules | grep -v '^??'; echo "H28 FINISHED $(date -u +%H:%M)"
