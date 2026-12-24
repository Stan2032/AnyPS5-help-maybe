#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd $S/asan || exit 1
while pgrep -f '^python3 -I .*asan_long.py' >/dev/null; do sleep 10; done
[ -z "$(git status --short | grep -v '^??')" ] || { echo "asan tree not clean"; git status --short | head -5; exit 1; }
git checkout -q --detach ff3009644e2 || exit 1; git log -1 --format='tree %h'
python3 $S/replay_bda_patch.py || { echo "REPLAY PATCH FAIL"; exit 1; }
F=core/libs/prx/libSceAgcDriver/tests/execution/WaterfallImages.cpp; sed -i 's/subgroupSize < 32u/subgroupSize < 8u/' $F; git diff --quiet -- $F && { echo "GATE NOT LOWERED"; exit 1; }
cmake -S . -B build > $S/asan_out2/cmake.log 2>&1; ninja -C build -j4 agc_shader_replay tests/agc_driver_waterfall_images_tests tests/agc_shader_memory_tests tests/agc_shader_disk_cache_tests > $S/asan_out2/r2build.log 2>&1 || { echo "BUILD FAIL"; grep -m3 -E 'error:|unknown target' $S/asan_out2/r2build.log; exit 1; }
export ASAN_OPTIONS=detect_leaks=0 UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_NO_SHADER_CACHE=1 ANYPS5_REQUIRE_VULKAN=1
RP=$(find build -type f -name agc_shader_replay | head -1)
echo "$(date -u +%H:%M) built; replay asan refs: $(nm $RP | grep -c __asan_report)"
san(){ grep -hE 'ERROR: AddressSanitizer|runtime error:' $1 | head -3; }
cap(){ t=$(date +%s); timeout 3000 $RP --prepare $2 > $S/asan_out2/cap_$1.log 2>&1; echo "$(date -u +%H:%M) $1 capture rc=$? $(($(date +%s)-t))s: $(grep -E '^  (prepared|resource analysis)' $S/asan_out2/cap_$1.log | head -1 | cut -c1-110) $(san $S/asan_out2/cap_$1.log)"; }
cap 28515 $S/req28515/in/shader_217207ec00_failed.req & cap WDL $S/reqwdl/in/shader_e001c80100.prepare.req & wait
for t in agc_shader_memory_tests agc_shader_disk_cache_tests; do VK_ICD_FILENAMES=$S/lvp2608_icd.json timeout 1500 build/tests/$t > $S/asan_out2/$t.log 2>&1; echo "$(date -u +%H:%M) $t rc=$? $(san $S/asan_out2/$t.log)"; done
for bl in off 1; do for w in 128 256; do for icd in lvp2608 lvp2626; do l=$S/asan_out2/wf_$bl.$w.$icd.log; [ $bl = off ] && unset APS5_BINDLESS_IMAGES || export APS5_BINDLESS_IMAGES=1; LP_NATIVE_VECTOR_WIDTH=$w VK_ICD_FILENAMES=$S/${icd}_icd.json timeout 1500 build/tests/agc_driver_waterfall_images_tests > $l 2>&1; echo "$(date -u +%H:%M) waterfall bindless=$bl width=$w $icd rc=$? subgroup=$(grep -oE 'subgroup=[0-9]+' $l | head -1) $(san $l)"; done; done; done
unset APS5_BINDLESS_IMAGES
git checkout -q -- core; echo "$(date -u +%H:%M) starting the remaining programs"
rm -f build/tests/agc_* 
python3 -I $S/asan_batches2.py $S/asan_rest.txt 8
