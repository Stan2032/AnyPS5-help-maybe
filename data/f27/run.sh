#!/bin/bash
# #28866 and PR 9 on today's main (counts resolved locally, not pushed); flat-lds and PR 5 alone on main, each with a control
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/f27; cd /home/user/proto-denorm || exit 1; B=build-spvt; M=$(cat $O/main)
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
A=/usr/share/vulkan/icd.d/lvp_icd.json; C=$S/lvp2608_icd.json; D=$S/lvp2626_icd.json
LT='^agc_(driver_waterfall.*|driver_image_table.*|driver_nested.*|shader_nested.*|shader_memory.*|shader_cache.*|driver_lane.*)$'
FL='^agc_driver_flat_aperture(s.*|_lds_bounds)$'; BD='^agc_(.*bda.*|driver_buffer.*|driver_flat.*|driver_scalar.*|shader_memory.*|shader_recompiler.*)$'
clean() { [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }; }
bld() { git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/$1.cmake 2>&1 || { echo "$1 CMAKE FAIL"; return 1; }
 T=$(python3 $S/agc_targets.py $B "$2" 2>/dev/null); nice ninja -j4 -C $B $T agc_shader_replay > $O/$1.build 2>&1 || { echo "$1 BUILD FAIL $(grep -m2 ' error: ' $O/$1.build | cut -c1-220)"; return 1; }; echo "$1 $(git rev-parse --short=11 HEAD) built $(date -u +%H:%M)"; }
t() { local n=$(basename $3 .json) L; L=$O/$1.$n.log; VK_ICD_FILENAMES=$3 ctest --test-dir $B -R "$2" -j3 --timeout 300 --output-on-failure -V > $L 2>&1
 echo "  $1 $n: pass=$(grep -cE 'Test +#.* Passed ' $L) skip=$(grep -cE 'Test +#.*\*\*\*Skipped' $L) VUID=$(grep -c 'VUID-' $L) layer=$(grep -c 'Insert instance layer "VK_LAYER_KHRONOS_validation"' $L) fail: $(grep -E 'Test +#.*\*\*\*(Failed|Timeout|Exception|Not Run)' $L | grep -oE 'agc_[a-z0-9_]+' | sort -u | tr '\n' ' ')"; }
two() { t "$1" "$2" $A; t "$1" "$2" $C; }
res() { python3 - <<'PY'
import re
p='core/shader/recompiler/ShaderDiskCache.cpp'; s=open(p).read()
h=re.findall(r'<<<<<<< .*?>>>>>>> [^\n]*\n',s,flags=re.S); assert len(h)==1 and len(re.findall('static_assert',h[0]))==4,h
a,b=h[0].split('=======\n'); g=lambda x,n:re.search(n+r'>\(\) == (\d+)',x).group(1)
assert (g(a,'BufferResource'),g(a,'ImageResource'),g(b,'BufferResource'),g(b,'ImageResource'))==('17','57','16','58'),h
open(p,'w').write(s.replace(h[0],a.split('\n',1)[1].replace('== 57','== 58')))
PY
}
for x in "r28866 topic/shader-lane-table-observed-loads" "rpr9 topic/shader-lane-table-nested-join"; do set -- $x; clean
 git checkout -q -B local/$1 origin/$2 && git merge -q --no-commit --no-ff $M > $O/$1.merge 2>&1; u=$(git diff --name-only --diff-filter=U); [ "$u" = core/shader/recompiler/ShaderDiskCache.cpp ] || { echo "$1 unexpected conflicts: $u"; git merge --abort; continue; }
 res || { echo "$1 RESOLVE FAIL"; git merge --abort; continue; }; git add core/shader/recompiler/ShaderDiskCache.cpp; git commit -q --no-verify -m "local merge"
 bld $1 "$LT" || continue; two $1 "$LT"
 python3 /home/user/claude-context/data/scripts/run_one_untimed.py $B agc_driver_image_table $O/$1.untimed 2>&1 | tail -1
 for r in $S/req28515/in/shader_217207ec00_failed.req $S/reqwdl/in/shader_e001c80100.prepare.req; do echo "  $(basename $r | cut -c1-20) $(timeout 600 $B/core/libs/prx/libSceAgcDriver/agc_shader_replay --prepare $r 2>&1 | grep -E '^  (prepared|resource analysis)' | head -1 | cut -c1-110)"; done
done
clean; git checkout -q --detach $M && git merge -q --no-edit origin/fix/agc-flat-lds-bounds-run-on-lavapipe > /dev/null 2>&1 || { echo FLAT MERGE FAIL; exit 1; }
if bld flat "$FL"; then for i in $A $C $D; do t flat "$FL" $i; done
 V=core/libs/prx/libSceAgcDriver/Execution/src/VulkanDevice.cpp; sed -i 's/target.allowBdaLookupUnroll = [^;]*;/target.allowBdaLookupUnroll = false;/' $V; git diff --quiet -- $V && echo "FLAT CONTROL NOT APPLIED"; bld flatctl "$FL" && two flatctl "$FL"; git checkout -q -- $V; fi
clean; git checkout -q --detach $M && git merge -q --no-edit origin/topic/shader-bda-store-one-lookup-on-main > /dev/null 2>&1 || { echo PR5 MERGE FAIL; exit 1; }
if bld pr5 "$BD"; then two pr5 "$BD"; F=core/shader/recompiler/SpirvBackend/src/SpirvBdaRead.cpp; git checkout -q $M -- $F; bld pr5ctl '^agc_.*bda.*contract.*$' && t pr5ctl '^agc_.*(bda.*contract|memory_decoder_tolerance).*$' $C; grep -hoE 'a bound V# write of[^"]*' $O/pr5ctl.*.log | sort -u | head -3; git checkout -q HEAD -- $F; fi
git checkout -q --detach $M; echo "F27 FINISHED $(date -u +%H:%M)"
