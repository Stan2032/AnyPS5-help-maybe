#!/bin/bash
# ts_main.sh: plain main's recompiler built in the same folder (same options) as the #28866 merge, with the fingerprint writer; then the folder is put back
S=/tmp/claude-0/s/148478877255/scratchpad; T=$S/ts; R=$T/core/shader/recompiler/Recompiler.cpp
git -C $T checkout -q upstream/main -- core/shader core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp; git -C $T diff --stat upstream/main -- core/shader | tail -1
python3 - "$R" <<'PY'
import sys
S='/tmp/claude-0/s/148478877255/scratchpad/'; p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s; open(p,'w').write(s.replace(a,a+open(S+'lc/hash_snippet.txt').read()))
PY
nice ninja -C $T/build -j3 tests/agc_shader_memory_tests core/libs/libs/unpatched/libSceAgcDriver.prx > $S/wv/h2.tsmain.log 2>&1; echo "main in the same folder: rc $? $(date -u +%H:%M)"
mkdir -p $S/wv/h2_tsmain; cp $T/build/core/libs/libs/unpatched/libSceAgcDriver.prx $T/build/tests/agc_shader_memory_tests $S/wv/h2_tsmain/; for l in libc.prx libkernel.prx; do cp $(readlink -f $T/build/core/libs/libs/unpatched/$l) $S/wv/h2_tsmain/$l; done
git -C $T checkout -q HEAD -- core; git -C $T status --short --ignore-submodules | grep -v '^??'
v=tsmain; rm -f $S/wv/fp2_$v.txt; cd $S/wv/h2_$v && env LD_LIBRARY_PATH=$S/wv/h2_$v APS5_HASH_FILE=$S/wv/fp2_$v.txt ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg setarch -R timeout 100 ./agc_shader_memory_tests > $S/wv/fp2_$v.log 2>&1; echo "$v exit $? lines $(wc -l < $S/wv/fp2_$v.txt)"
python3 $S/wv/fpcmp.py $S/wv/fp2_tsmain.txt $S/wv/fp2_pr28866.txt | cut -c1-200 | head -20
