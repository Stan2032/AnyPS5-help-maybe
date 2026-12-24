#!/bin/bash
# main 2ed5421 + both test branches + four new test-only patches, one build dir, strictly in sequence
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/noskip; F=core/libs/prx/libSceAgcDriver/tests/execution; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d; N=/home/user/claude-context/data
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git checkout -q -B local/testfix 2ed5421fbcd && git merge -q --no-edit --no-verify origin/fix/agc-flat-lds-bounds-run-on-lavapipe && git merge -q --no-edit --no-verify origin/fix/agc-tests-idle-store-race || { echo MERGE STOP; exit 1; }
for p in $O/flat_patch.diff $O/race3.diff $N/layered2x/fix.diff $N/resinfo/fix.diff; do git apply $p || { echo "APPLY STOP $p"; exit 1; }; done
git -c user.name=x -c user.email=x@x commit -qam "local: test fixes" --no-verify; git -c protocol.file.allow=always submodule update --init --recursive -q; cmake -S . -B build > $O/tf_cmake.log 2>&1 || { echo CMAKE STOP; exit 1; }
FL="tests/agc_driver_flat_apertures_tests tests/agc_driver_flat_aperture_lds_bounds_tests"; RC="tests/agc_driver_storage_read_during_idle_store_tests tests/agc_driver_copy_surface_bytes_tests"; MORE="tests/agc_driver_layered_array_color_draw_tests tests/agc_driver_image_resinfo_dimension_tests"
export ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true ANYPS5_NO_SHADER_CACHE=1
b(){ n=$1; shift; nice ninja -C build "$@" > $O/tf_$n.log 2>&1 || { echo "BUILD STOP $n"; grep -m3 error: $O/tf_$n.log; exit 1; }; echo "built $n $(date -u +%H:%M)"; }
M="25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json main:$S/lvp_main_icd.json"
b fix $FL $RC $MORE
r(){ for p in $M; do for c in avx native; do o=$O/tf_$1_${p%%:*}_$c.log; env $([ $c = avx ] && echo GALLIUM_OVERRIDE_CPU_CAPS=avx) VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$2" -j4 --timeout 200 --schedule-random --repeat until-fail:$3 -V > $o 2>&1; echo "$1 ${p%%:*} $c: $(grep -E 'tests passed|tests failed' $o) skip=$(grep -cE '\*\*\*Skipped' $o) segv=$(grep -c SegFault $o) VUID=$(grep -c VUID- $o)"; done; done; }
r fixed '^agc_driver_(flat_aperture(s_[245]|_lds_bounds)|storage_read_during_idle_store|copy_surface_bytes|layered_array_color_draw|image_resinfo_dimension)$' 3
run(){ for t in $RC; do for icd in lvp2608 lvp2626; do p=0; k=0; f=0; m=; for i in 1 2 3 4 5; do GALLIUM_OVERRIDE_CPU_CAPS=avx VK_ICD_FILENAMES=$S/${icd}_icd.json timeout 100 build/$t > $O/tf_run.log 2>&1; case $? in 0) p=$((p+1));; 77) k=$((k+1));; *) f=$((f+1)); m=$(grep -vE '^\[|^$' $O/tf_run.log | tail -1);; esac; done; echo "$1 $(basename $t) $icd: pass=$p skip=$k bad=$f ${m:+| $m}"; done; done; }
for t in $RC; do for icd in lvp2608 lvp2626; do f=0; n=0; for i in $(seq 1 10); do pids=""; for j in 1 2 3 4 5 6; do GALLIUM_OVERRIDE_CPU_CAPS=avx VK_ICD_FILENAMES=$S/${icd}_icd.json timeout 200 build/$t > $O/tf_l$j.log 2>&1 & pids="$pids $!"; done; for q in $pids; do wait $q; x=$?; n=$((n+1)); [ $x = 0 ] || [ $x = 77 ] || f=$((f+1)); done; done; echo "load, with switch, $(basename $t) $icd: $f bad of $n"; done; done
python3 - <<'PY' || { echo DELAY STOP; exit 1; }
F='core/libs/prx/libSceAgcDriver/tests/execution/'
for f,a in (('StorageReadDuringIdleStore.cpp','    Require(StorageTexture::FindPending(surface.Address(), SurfaceBytes) != nullptr, "idle store read: the GPU producer'),('CopySurfaceBytes.cpp','    Require(StorageTexture::FindPending(address, SurfaceBytes) != nullptr, "surface byte copy: producer left')):
    s=open(F+f).read(); assert s.count(a)==1; s=s.replace(a,'    std::this_thread::sleep_for(std::chrono::milliseconds(200));\n'+a)
    s='#include <chrono>\n#include <thread>\n'+s; open(F+f,'w').write(s)
PY
b delay $RC; run "200 ms, with switch"
sed -i '/^int main() {$/,/^    try {$/{/^#ifdef _WIN32$/,/^#endif$/d}' $F/StorageReadDuringIdleStore.cpp $F/CopySurfaceBytes.cpp; echo "switch lines left: $(grep -c NO_IDLE_STORE $F/StorageReadDuringIdleStore.cpp) $(grep -c NO_IDLE_STORE $F/CopySurfaceBytes.cpp)"
b delaynoswitch $RC; run "200 ms, without switch"; git checkout -q -- core
V=core/libs/prx/libSceAgcDriver/Execution/src/VulkanDevice.cpp; sed -i 's/target.allowBdaLookupUnroll = state->driverId == VK_DRIVER_ID_MESA_LLVMPIPE;/target.allowBdaLookupUnroll = false;/' $V; git diff --quiet -- $V && echo "CONTROL NOT APPLIED"
b nounroll $FL; r nounroll '^agc_driver_flat_apertures_[245]$' 1; git checkout -q -- core
python3 tools/check_conventions.py --base 2ed5421fbcd 2>&1 | tail -1; git status --short --ignore-submodules | grep -v '^??'; echo finished
