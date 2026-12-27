#!/bin/bash
# #28866 and PR 9 on today's main (counts resolved locally, not pushed); flat-lds and PR 5 alone on main, each with a control
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/f27; cd /home/user/proto-denorm || exit 1; while ! grep -qE 'LANE FINISHED|STOP' $O/lane.txt; do sleep 5; done; B=build-spvt; M=$(cat $O/main)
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
R='^(agc_driver_bda.*|shader_memory_decoder_tolerance)$'; F=core/shader/recompiler/SpirvBackend/src/SpirvBdaRead.cpp
clean; git checkout -q --detach $M && git merge -q --no-edit origin/topic/shader-bda-store-one-lookup-on-main > /dev/null 2>&1 || { echo STOP merge; exit 1; }
bld p5b "$R" && two p5b "$R"
git checkout -q $M -- $F; git diff --quiet HEAD -- $F && echo "CONTROL NOT APPLIED"; bld p5bctl "$R" && two p5bctl "$R"; git reset -q -- $F; git checkout -q -- $F
grep -hoE '(a bound|a runtime|a dword|the multi)[^"]*write lookup[^"]*' $O/p5bctl.*.log | sort | uniq -c | head -5
git checkout -q --detach $M; echo "P5 FINISHED $(date -u +%H:%M)"
