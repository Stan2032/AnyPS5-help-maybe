#!/bin/bash
# tmut.sh: break the call of the lane check in ResourceTracker.cpp, build the driver, run the waterfall test at 8 and 32 lanes
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/w28866; F=$W/core/shader/recompiler/Optimization/src/ResourceTracker.cpp; U=$W/build/core/libs/libs/unpatched; C='!LanesImply(m_program, *handle.Parent(), *observed, *reads[0].written)'
export LP_NATIVE_VECTOR_WIDTH=1024 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg
cp $F $S/wl/save/tracker.tmut
mut() { # name, replacement for the call
  cp $S/wl/save/tracker.tmut $F; python3 - "$F" "$C" "$2" <<'PY'
import sys
p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1, 'call not found'; open(p,'w').write(s.replace(a,b))
PY
  ninja -C $W/build core/libs/libs/unpatched/libSceAgcDriver.prx > $S/wl/tmut.$1.build 2>&1 || { echo "$1: BUILD FAILED"; grep -m2 error: $S/wl/tmut.$1.build; return; }
  for n in 8 32; do if [ $n = 8 ]; then e="GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json"; else e="VK_ICD_FILENAMES=$S/mesa/lvp32l.json"; fi
    o=$(env $e timeout 250 $W/build/tests/agc_driver_waterfall_images_tests 2>&1); r=$?; echo "$1, $n lanes: rc=$r $(echo "$o" | grep -aE 'passed|skipped, the host|AGC graphics|not a valid|Error|error' | head -1 | cut -c1-190)"; done
}
mut none '!LanesImply(m_program, *handle.Parent(), *observed, *reads[0].written)'
mut always_yes 'false'
mut always_no 'true'
mut swapped '!LanesImply(m_program, *handle.Parent(), *reads[0].written, *observed)'
mut entry_block '!LanesImply(m_program, *m_program.BlockOrder().front(), *observed, *reads[0].written)'
cp $S/wl/save/tracker.tmut $F; ninja -C $W/build core/libs/libs/unpatched/libSceAgcDriver.prx > /dev/null 2>&1; cmp $U/libSceAgcDriver.prx $S/wl/w6new/libSceAgcDriver.prx && echo "restored: same driver as before"
