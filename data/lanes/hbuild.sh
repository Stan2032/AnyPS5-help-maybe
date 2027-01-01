#!/bin/bash
# two drivers and two plan tests that write a fingerprint of every compiled module: #28866's own proof (hhead) and the general check (hnew)
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/w28866; R=$W/core/shader/recompiler/Recompiler.cpp; F=$W/core/shader/recompiler/Optimization/src/ResourceTracker.cpp; U=$W/build/core/libs/libs/unpatched
cp $R $S/wl/save/Recompiler.keep.cpp; cp $F $S/wl/save/tracker.h.keep.cpp
python3 - "$R" <<'PY'
import sys
S='/tmp/claude-0/s/148478877255/scratchpad/'; p=sys.argv[1]; s=open(p).read(); a='void dumpFinalSpirv(const RecompileRequest& request, const RecompileResult& result) {\n'; assert s.count(a)==1 and 'APS5_HASH_FILE' not in s; open(p,'w').write(s.replace(a,a+open(S+'lc/hash_snippet.txt').read()))
PY
for v in hhead hnew; do
  [ $v = hhead ] && cp $S/wl/RT.head.cpp $F || cp $S/wl/save/tracker.h.keep.cpp $F
  nice ninja -C $W/build core/libs/libs/unpatched/libSceAgcDriver.prx agc_shader_memory_tests > $S/wl/hbuild.$v.log 2>&1; echo "$v rc=$? $(date -u +%H:%M)"
  mkdir -p $S/wl/$v; cp $U/libSceAgcDriver.prx $W/build/tests/agc_shader_memory_tests $S/wl/$v/; for l in libc.prx libkernel.prx; do ln -sf $U/$l $S/wl/$v/$l; done
done
cp $S/wl/save/Recompiler.keep.cpp $R; cp $S/wl/save/tracker.h.keep.cpp $F; git -C $W status --short --ignore-submodules | grep -v '^??'; echo HBUILD DONE
