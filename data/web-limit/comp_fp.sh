#!/bin/bash
# Computed: final SPIR-V of Pointers against Computed on top of it, in wbase; restored at the end
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wbase; B=$W/build; R=$W/core/shader/recompiler/Recompiler.cpp; TST=core/libs/prx/libSceAgcDriver/tests/execution/DescriptorWebFaults.cpp; U=$B/core/libs/libs/unpatched; D=$S/wv/cfp; F=$S/wv/fpcp; mkdir -p $F
BASE=$(git -C $W rev-parse fix/shader-split-descriptor-guards); T="agc_driver_image_table_tests agc_driver_waterfall_images_tests agc_driver_descriptor_web_faults_tests agc_driver_guarded_descriptor_source_tests"
export MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg
git -C $W checkout -q $BASE -- $TST
for v in fix base; do
  [ $v = base ] && git -C $W checkout -q $BASE -- core/shader
  python3 - "$R" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s
open(p,'w').write(s.replace(a,a+open('/tmp/claude-0/s/148478877255/scratchpad/lc/hash_snippet.txt').read()))
PY
  nice -n 5 ninja -C $B -j2 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests $T > $S/wv/cfp.$v.log 2>&1; echo "$v built $? $(date -u +%H:%M)"
  mkdir -p ${D}_$v; cp $U/libSceAgcDriver.prx $U/libc.prx $U/libkernel.prx $(find $B -name agc_shader_memory_tests -type f | head -1) ${D}_$v/; md5sum ${D}_$v/libSceAgcDriver.prx | cut -c1-12
  git -C $W checkout -q HEAD -- core/shader/recompiler/Recompiler.cpp
done
plan(){ cd ${D}_$1 && env LD_LIBRARY_PATH=${D}_$1 APS5_HASH_FILE=$F/plan_$1.txt setarch -R timeout 900 ./agc_shader_memory_tests > $F/plan_$1.log 2>&1; echo "plan $1 exit $? lines $(wc -l < $F/plan_$1.txt)"; }
plan base & plan fix & wait; python3 $S/wv/fpcmp.py $F/plan_base.txt $F/plan_fix.txt | cut -c1-200 | head -14
ex(){ env LD_LIBRARY_PATH=${D}_$1 APS5_HASH_FILE=$F/$3_$1.txt LP_NATIVE_VECTOR_WIDTH=1024 VK_ICD_FILENAMES=$S/mesa/lvp32l.json timeout 600 $B/tests/$2 > $F/$3_$1.log 2>&1; echo "$3 $1 exit $? lines $(wc -l < $F/$3_$1.txt 2>/dev/null)"; }
for p in "agc_driver_image_table_tests table" "agc_driver_waterfall_images_tests water" "agc_driver_descriptor_web_faults_tests webs" "agc_driver_guarded_descriptor_source_tests guard"; do ex base $p & ex fix $p & wait; set -- $p; python3 $S/wv/fpcmp.py $F/$2_base.txt $F/$2_fix.txt | cut -c1-200 | head -12; done
git -C $W checkout -q HEAD -- core/shader $TST; nice -n 5 ninja -C $B -j2 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests $T > $S/wv/cfp.restore.log 2>&1; echo "restored $? dirty $(git -C $W status --short --ignore-submodules | grep -vc '^??')"
echo "COMP FP DONE $(date -u +%H:%M)"
