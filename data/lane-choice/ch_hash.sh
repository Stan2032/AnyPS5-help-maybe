#!/bin/bash
# Choice: same SPIR-V for everything main + 34602 compiles? Two hashed builds from ts, the BASE plan test on both; then ts is restored
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/ts; B=$W/build; BASE=bb51420cbc4; R=$W/core/shader/recompiler/Recompiler.cpp; TST=core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp; U=$B/core/libs/libs/unpatched
git -C $W checkout -q $BASE -- $TST
for v in fix base; do
  [ $v = base ] && git -C $W checkout -q $BASE -- core/shader
  python3 - "$R" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s
open(p,'w').write(s.replace(a,a+open('/tmp/claude-0/s/148478877255/scratchpad/lc/hash_snippet.txt').read()))
PY
  nice -n 5 ninja -C $B -j3 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests > $S/wv/ch_hash.$v.log 2>&1; echo "$v hashed $? $(date -u +%H:%M)"
  mkdir -p $S/lc/h4_$v; cp $U/libSceAgcDriver.prx $U/libc.prx $U/libkernel.prx $(find $B -name agc_shader_memory_tests -type f | head -1) $S/lc/h4_$v/; md5sum $S/lc/h4_$v/libSceAgcDriver.prx | cut -c1-12
  git -C $W checkout -q HEAD -- core/shader/recompiler/Recompiler.cpp
done
git -C $W checkout -q HEAD -- core/shader $TST; nice -n 5 ninja -C $B -j3 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests > $S/wv/ch_hash.restore.log 2>&1; echo "restored $? dirty $(git -C $W status --short --ignore-submodules | grep -vc '^??') $(md5sum $U/libSceAgcDriver.prx | cut -c1-12) (want a98e535106d9)"
mkdir -p $S/lc/fp4; D=$(date +%s)
plan(){ cd $S/lc/h4_$1 && env LD_LIBRARY_PATH=$S/lc/h4_$1 APS5_HASH_FILE=$S/lc/fp4/plan_$1.$D.txt ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg setarch -R timeout 900 ./agc_shader_memory_tests > $S/lc/fp4/plan_$1.$D.log 2>&1; echo "plan $1 exit $? lines $(wc -l < $S/lc/fp4/plan_$1.$D.txt)"; }
plan base & plan fix & wait
python3 $S/wv/fpcmp.py $S/lc/fp4/plan_base.$D.txt $S/lc/fp4/plan_fix.$D.txt
ex(){ env LD_LIBRARY_PATH=$S/lc/h4_$1 APS5_HASH_FILE=$S/lc/fp4/$3_$1.$D.txt LP_NATIVE_VECTOR_WIDTH=1024 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=$S/mesa/lvp32l.json timeout 300 $B/tests/$2 > $S/lc/fp4/$3_$1.$D.log 2>&1; echo "$3 $1 exit $? lines $(wc -l < $S/lc/fp4/$3_$1.$D.txt 2>/dev/null)"; }
for p in "agc_driver_image_table_tests table" "agc_driver_waterfall_images_tests water" "agc_driver_descriptor_web_faults_tests webs"; do ex base $p & ex fix $p & wait; set -- $p; python3 $S/wv/fpcmp.py $S/lc/fp4/$2_base.$D.txt $S/lc/fp4/$2_fix.$D.txt | cut -c1-200 | head -12; done
echo "CHOICE HASH DONE $(date -u +%H:%M)"
