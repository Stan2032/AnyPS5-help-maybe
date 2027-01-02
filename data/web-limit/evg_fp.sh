#!/bin/bash
# Evergate 2f8c48fc18c: final SPIR-V against Pointers (base side reused from comp_fp.sh), built in wbase; restored at the end
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wbase; B=$W/build; R=$W/core/shader/recompiler/Recompiler.cpp; TST=core/libs/prx/libSceAgcDriver/tests/execution/DescriptorWebFaults.cpp; U=$B/core/libs/libs/unpatched; F=$S/wv/fpcp; E=$S/wv/fpev; D=$S/wv/efp_fix; mkdir -p $E $D
T="agc_driver_image_table_tests agc_driver_waterfall_images_tests agc_driver_descriptor_web_faults_tests agc_driver_guarded_descriptor_source_tests"
export MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg
git -C $W checkout -q fix/shader-split-descriptor-guards -- $TST; git -C $W checkout -q 2f8c48fc18c -- core/shader
python3 - "$R" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s
open(p,'w').write(s.replace(a,a+open('/tmp/claude-0/s/148478877255/scratchpad/lc/hash_snippet.txt').read()))
PY
nice -n 5 ninja -C $B -j2 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests $T > $S/wv/efp.log 2>&1; echo "built $? $(date -u +%H:%M)"
cp $U/libSceAgcDriver.prx $U/libc.prx $U/libkernel.prx $(find $B -name agc_shader_memory_tests -type f | head -1) $D/
(cd $D && env LD_LIBRARY_PATH=$D APS5_HASH_FILE=$E/plan.txt setarch -R timeout 900 ./agc_shader_memory_tests > $E/plan.log 2>&1; echo "plan exit $?"); python3 $S/wv/fpcmp.py $F/plan_base.txt $E/plan.txt | cut -c1-200 | head -8
for p in "agc_driver_image_table_tests table" "agc_driver_waterfall_images_tests water" "agc_driver_descriptor_web_faults_tests webs" "agc_driver_guarded_descriptor_source_tests guard"; do set -- $p; env LD_LIBRARY_PATH=$D APS5_HASH_FILE=$E/$2.txt LP_NATIVE_VECTOR_WIDTH=1024 VK_ICD_FILENAMES=$S/mesa/lvp32l.json timeout 600 $B/tests/$1 > $E/$2.log 2>&1; echo "$2 exit $?"; python3 $S/wv/fpcmp.py $F/$2_base.txt $E/$2.txt | cut -c1-200 | head -8; done
git -C $W checkout -q HEAD -- core/shader $TST; nice -n 5 ninja -C $B -j2 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests $T > $S/wv/efp.restore.log 2>&1; echo "restored $? dirty $(git -C $W status --short --ignore-submodules | grep -vc '^??')"
echo "EVG FP DONE $(date -u +%H:%M)"
