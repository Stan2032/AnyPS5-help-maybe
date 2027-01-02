#!/bin/bash
# r28866.sh: today's main against today's main + #28866 (private trial merge): tests and a fingerprint of every compiled module
S=/tmp/claude-0/s/148478877255/scratchpad
while pgrep -f "ninja -C $S/ts/build" >/dev/null; do sleep 3; done; echo "merged build: $(tail -1 $S/wv/b28866.log | cut -c1-120) $(date -u +%H:%M)"
git -C $S/wbase diff > $S/wv/cap_v1_now.patch; git -C $S/wbase checkout -q -- core/shader/recompiler/Optimization
mkh(){ T=$1; N=$2; R=$T/core/shader/recompiler/Recompiler.cpp
python3 - "$R" <<'PY'
import sys
S='/tmp/claude-0/s/148478877255/scratchpad/'; p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s; open(p,'w').write(s.replace(a,a+open(S+'lc/hash_snippet.txt').read()))
PY
nice ninja -C $T/build -j4 core/libs/libs/unpatched/libSceAgcDriver.prx tests/agc_shader_memory_tests > $S/wv/h2.$N.log 2>&1; echo "$N hashed rc $? $(date -u +%H:%M)"
mkdir -p $S/wv/h2_$N; cp $T/build/core/libs/libs/unpatched/libSceAgcDriver.prx $T/build/tests/agc_shader_memory_tests $S/wv/h2_$N/; for l in libc.prx libkernel.prx; do cp $(readlink -f $T/build/core/libs/libs/unpatched/$l) $S/wv/h2_$N/$l; done
git -C $T checkout -q -- core/shader/recompiler/Recompiler.cpp
nice ninja -C $T/build -j4 $3 > $S/wv/p2.$N.log 2>&1; echo "$N plain rc $? $(date -u +%H:%M)"
mkdir -p $S/wv/p2_$N; cp $T/build/core/libs/libs/unpatched/libSceAgcDriver.prx $S/wv/p2_$N/; for l in libc.prx libkernel.prx; do cp $(readlink -f $T/build/core/libs/libs/unpatched/$l) $S/wv/p2_$N/$l; done; }
U="core/libs/libs/unpatched/libSceAgcDriver.prx tests/agc_shader_memory_tests"
mkh $S/ts pr28866 "$U tests/agc_driver_image_table_tests tests/agc_driver_waterfall_images_tests tests/agc_driver_image_table_cache_tests"
mkh $S/wbase main "$U tests/agc_driver_image_table_tests"
git -C $S/wbase apply $S/wv/cap_v1_now.patch; echo "cap fix back: $(git -C $S/wbase diff --stat | tail -1)"
echo BUILDS DONE
