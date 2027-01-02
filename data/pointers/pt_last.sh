#!/bin/bash
# Pointers, last part: every timeout of the full run alone, then the SPIR-V of untouched main against the fix; the tree is restored at the end
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wmain; B=$W/build; BASE=848cce6735e; L=$S/wv/full_pt_2626.log; R=$W/core/shader/recompiler/Recompiler.cpp; TST=core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp; U=$B/core/libs/libs/unpatched; D=$S/wv/h5; WANT=2d73d0dce3c5
O=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/b9bv8vdzf.output
until grep -q 'FULL full_pt_2626 DONE' $O; do sleep 5; done
export GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg
for t in $(grep -E 'Test +#[0-9]+: ' $L | grep -vE ' Passed |\*\*\*Skipped' | sed -E 's/.*: ([a-z0-9_]+) .*/\1/'); do s=$(date +%s); VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json timeout 400 python3 /home/user/claude-context/data/scripts/run_one_untimed.py $B $t $S/wv/alone_$t.log > $S/wv/alone_$t.out 2>&1; echo "alone $t exit $? $(($(date +%s)-s))s VUID $(grep -c VUID $S/wv/alone_$t.log)"; done
[ "$(md5sum $U/libSceAgcDriver.prx | cut -c1-12)" = $WANT ] || echo "note: library is $(md5sum $U/libSceAgcDriver.prx | cut -c1-12), wanted $WANT"
git -C $W checkout -q $BASE -- $TST
for v in fix base; do
  [ $v = base ] && git -C $W checkout -q $BASE -- core/shader
  python3 - "$R" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s
open(p,'w').write(s.replace(a,a+open('/tmp/claude-0/s/148478877255/scratchpad/lc/hash_snippet.txt').read()))
PY
  nice -n 5 ninja -C $B -j3 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests > $S/wv/pt_hash.$v.log 2>&1; echo "$v hashed $? $(date -u +%H:%M)"
  mkdir -p ${D}_$v; cp $U/libSceAgcDriver.prx $U/libc.prx $U/libkernel.prx $(find $B -name agc_shader_memory_tests -type f | head -1) ${D}_$v/; md5sum ${D}_$v/libSceAgcDriver.prx | cut -c1-12
  git -C $W checkout -q HEAD -- core/shader/recompiler/Recompiler.cpp
done
git -C $W checkout -q HEAD -- core/shader $TST; nice -n 5 ninja -C $B -j3 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests > $S/wv/pt_hash.restore.log 2>&1; echo "restored $? dirty $(git -C $W status --short --ignore-submodules | grep -vc '^??') $(md5sum $U/libSceAgcDriver.prx | cut -c1-12) (want $WANT)"
F=$S/wv/fp5; mkdir -p $F
plan(){ cd ${D}_$1 && env LD_LIBRARY_PATH=${D}_$1 APS5_HASH_FILE=$F/plan_$1.txt setarch -R timeout 900 ./agc_shader_memory_tests > $F/plan_$1.log 2>&1; echo "plan $1 exit $? lines $(wc -l < $F/plan_$1.txt)"; }
plan base & plan fix & wait; python3 $S/wv/fpcmp.py $F/plan_base.txt $F/plan_fix.txt | cut -c1-200 | head -14
ex(){ env -u GALLIUM_OVERRIDE_CPU_CAPS LD_LIBRARY_PATH=${D}_$1 APS5_HASH_FILE=$F/$3_$1.txt LP_NATIVE_VECTOR_WIDTH=1024 VK_ICD_FILENAMES=$S/mesa/lvp32l.json timeout 400 $B/tests/$2 > $F/$3_$1.log 2>&1; echo "$3 $1 exit $? lines $(wc -l < $F/$3_$1.txt 2>/dev/null)"; }
for p in "agc_driver_image_table_tests table" "agc_driver_waterfall_images_tests water" "agc_driver_descriptor_web_faults_tests webs"; do ex base $p & ex fix $p & wait; set -- $p; python3 $S/wv/fpcmp.py $F/$2_base.txt $F/$2_fix.txt | cut -c1-200 | head -12; done
echo "PT LAST DONE $(date -u +%H:%M)"
