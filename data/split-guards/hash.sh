#!/bin/bash
# hash.sh: drivers and plan tests that write a fingerprint of every compiled module, from untouched main and from the fix; then the normal builds
S=/tmp/claude-0/s/148478877255/scratchpad
mk(){ T=$1; N=$2; R=$T/core/shader/recompiler/Recompiler.cpp; cp $R $S/wv/Recompiler.$N.keep
python3 - "$R" <<'PY'
import sys
S='/tmp/claude-0/s/148478877255/scratchpad/'; p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s; open(p,'w').write(s.replace(a,a+open(S+'lc/hash_snippet.txt').read()))
PY
cmake -S $T -B $T/build > $S/wv/cmake.$N.log 2>&1 || { echo "cmake $N failed"; tail -3 $S/wv/cmake.$N.log; }
nice ninja -C $T/build -j4 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests > $S/wv/hash.$N.log 2>&1; echo "$N hashed rc $? $(date -u +%H:%M)"
mkdir -p $S/wv/hash_$N; cp $T/build/core/libs/libs/unpatched/libSceAgcDriver.prx $T/build/tests/agc_shader_memory_tests $S/wv/hash_$N/; for l in libc.prx libkernel.prx; do cp $(readlink -f $T/build/core/libs/libs/unpatched/$l) $S/wv/hash_$N/$l; done
cp $S/wv/Recompiler.$N.keep $R
nice ninja -C $T/build -j4 core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests > $S/wv/plain.$N.log 2>&1; echo "$N plain rc $? $(date -u +%H:%M)"
mkdir -p $S/wv/now_$N; cp $T/build/core/libs/libs/unpatched/libSceAgcDriver.prx $S/wv/now_$N/; for l in libc.prx libkernel.prx; do cp $(readlink -f $T/build/core/libs/libs/unpatched/$l) $S/wv/now_$N/$l; done
git -C $T status --short --ignore-submodules | grep -v '^??'; }
mk $S/wbase base; mk $S/wmain fix; echo HASH DONE
