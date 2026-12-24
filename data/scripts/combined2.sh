#!/bin/bash
# today's main d89ffa6 + all our branches (local/combined): targeted lane/table/new-main tests, captures, gate-lowered waterfall; then the full ^agc_ build
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git checkout -q --detach local/combined2 && git log --oneline -1
git -c protocol.file.allow=always submodule update --init --recursive -q 2>&1 | grep -i fatal | head -2; cmake -S . -B build > $S/cm2_cmake.log 2>&1 || { echo CMAKE FAIL; exit 1; }
R='^(agc_shader_memory|agc_shader_disk_cache|agc_shader_lane_table|agc_shader_nested|agc_driver_(waterfall_images|image|mesh_image_table|read_first_lane|nested|sampler_table|pointer_.*table|select_distinct|partial_wave|storage_eviction|formatted_store|runtime_images|d16|flat_aperture_lds)|.*(read_lane|constant_select|lane_read|resinfo))'
T=$(python3 - "$R" <<'PY'
import re,sys,glob
r=re.compile(sys.argv[1]); t=set()
for f in glob.glob('build/**/CTestTestfile.cmake',recursive=True):
    for n,c in re.findall(r'add_test\(\[=*\[([^\]]+)\]=*\] "([^"]+)"',open(f).read()):
        if r.search(n) and '/tests/' in c: t.add('tests/'+c.rsplit('/tests/',1)[1])
print(' '.join(sorted(t)))
PY
); echo "programs $(echo $T | wc -w)"
python3 $S/replay_bda_patch.py || { echo PATCH FAIL; git checkout -q -- .; exit 1; }
nice ninja -C build $T agc_shader_replay > $S/cm2_build.log 2>&1 || { echo "BUILD FAIL"; grep -m3 error: $S/cm2_build.log; git checkout -q -- .; exit 1; }
git checkout -q -- core/libs/prx/libSceAgcDriver/tools/ShaderReplay.cpp; echo "built $(date -u +%H:%M)"
export ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
for q in $S/req28515/in/shader_217207ec00_failed.req $S/reqwdl/in/shader_e001c80100.prepare.req; do echo "$(basename $q | cut -c1-17) $(timeout 900 build/core/libs/prx/libSceAgcDriver/agc_shader_replay --prepare $q 2>&1 | grep -E '^  (prepared|resource analysis)' | head -1 | cut -c1-120)"; done
for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json; do n=${p%%:*}; o=$S/cm2_t_$n.log
 VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$R" -j3 --timeout 300 -V > $o 2>&1
 echo "$n: PASSED=$(grep -cE ' Passed ' $o) SKIPPED=$(grep -cE '\*\*\*Skipped' $o) VUID=$(grep -c VUID- $o) $(grep -E '% tests passed' $o)"; grep -E '\*\*\*(Failed|Exception|Timeout|Not Run)' $o | head -12 | cut -c1-120; done
F=core/libs/prx/libSceAgcDriver/tests/execution/WaterfallImages.cpp; sed -i 's/subgroupSize < 32u/subgroupSize < 8u/' $F; git diff --quiet -- $F && echo "GATE NOT LOWERED"
nice ninja -C build tests/agc_driver_waterfall_images_tests > /dev/null 2>&1 || echo "WF BUILD FAIL"
wf(){ o=$S/cm2_wf_$1_$3_$4.log; APS5_BINDLESS_IMAGES=${3#off} LP_NATIVE_VECTOR_WIDTH=$4 VK_ICD_FILENAMES=$2 ctest --test-dir build -R '^agc_driver_waterfall_images$' -V > $o 2>&1; grep -q 'images \.* *Passed' $o && ! grep -q VUID- $o && echo ok || echo "FAIL $1 $3 $4"; }
for p in 25:/usr/share/vulkan/icd.d/lvp_icd.json 26:$S/lvp2608_icd.json; do for b in 1 off; do for w in 256 512; do wf ${p%%:*} ${p#*:} $b $w & done; wait; done; done > $S/cm2_wf.txt; echo "waterfall, gate lowered: $(grep -c '^ok' $S/cm2_wf.txt) of 8"; grep FAIL $S/cm2_wf.txt
git checkout -q -- $F; echo finished
