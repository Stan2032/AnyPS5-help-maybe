#!/bin/bash
# flat-lds skip-removal branch + main 2c78026 + removal of the FlatApertures 2/4/5 llvmpipe skip; 3 runs x 3 Mesas x avx/native; control: allowBdaLookupUnroll off
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/noskip; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
while ! grep -qE '^done|FAIL|DIRTY' $O/layered.txt; do sleep 5; done
cd /home/user/proto-denorm || exit 1; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git checkout -q -B local/flatskips origin/fix/agc-flat-lds-bounds-run-on-lavapipe && git merge -q --no-edit --no-verify 2c78026c6ad || { echo MERGE FAIL; exit 1; }
python3 - <<'PY' || { echo PATCH FAIL; exit 1; }
import re
p='core/libs/prx/libSceAgcDriver/tests/execution/FlatApertures.cpp'; s=open(p).read()
a=s.index('bool CrashesOldLlvmpipe('); b=s.index('\n}\n',a)+3; s=s[:a]+s[b:].lstrip('\n')
s=re.sub(r'\n\n\n+','\n\n',s)
s,k=re.subn(r'        if \(CrashesOldLlvmpipe\(\*device, part, parts\)\) \{\n.*?\n        \}\n','',s,flags=re.S); assert k==1
open(p,'w').write(s)
PY
git diff | cat > $O/flat_patch.diff; T="tests/agc_driver_flat_apertures_tests tests/agc_driver_flat_aperture_lds_bounds_tests"
nice ninja -C build $T > $O/fl.log 2>&1 || { echo BUILD FAIL; grep -m3 error: $O/fl.log; exit 1; }
export ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true
R='^agc_driver_flat_aperture(s_[245]|_lds_bounds)$'
r(){ for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json; do for c in avx native; do n=${p%%:*}; o=$O/fl_$1_${n}_$c.log; env $([ $c = avx ] && echo GALLIUM_OVERRIDE_CPU_CAPS=avx) VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$R" -j4 --timeout 200 --schedule-random $2 -V > $o 2>&1; echo "$1 $n $c: PASSED=$(grep -cE ' Passed ' $o) SKIPPED=$(grep -cE '\*\*\*Skipped' $o) SEGV=$(grep -c 'SegFault' $o) FAILED=$(grep -c '\*\*\*Failed' $o) VUID=$(grep -c VUID- $o)"; done; done; }
r removed; r removed2; r removed3
python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1
sed -i 's/target.allowBdaLookupUnroll = state->driverId == VK_DRIVER_ID_MESA_LLVMPIPE;/target.allowBdaLookupUnroll = false;/' core/libs/prx/libSceAgcDriver/Execution/src/VulkanDevice.cpp; git diff --quiet -- core/libs/prx/libSceAgcDriver/Execution && { echo "CONTROL NOT APPLIED"; }
nice ninja -C build $T > $O/fl2.log 2>&1 || echo CONTROL BUILD FAIL; r control; git checkout -q -- core/libs/prx/libSceAgcDriver/Execution; git status --short --ignore-submodules | grep -v '^??'; echo done
