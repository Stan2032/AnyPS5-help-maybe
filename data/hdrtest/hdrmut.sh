#!/bin/bash
# the new header cases: PR as is, then each condition removed
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; git checkout -q --detach local/hdr-tests || exit 1; F=core/shader/recompiler/SpirvBackend/src/SpirvBdaLookup.cpp
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
t(){ nice ninja -C build agc_driver_bda_device_tests > $S/hm.b 2>&1 || { echo "$1 BUILD FAILED"; grep -m3 error: $S/hm.b; return; }; timeout 300 build/tests/agc_driver_bda_device_tests > $S/hm.$1.log 2>&1; c=$?; echo "$1 rc=$c VUID=$(grep -c VUID- $S/hm.$1.log) $(tail -1 $S/hm.$1.log | cut -c1-160)"; }
[ "$1" = quick ] && { t asis; exit; }
m(){ python3 - "$F" "$2" "$3" <<'PY'
import sys
p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,(s.count(a),a); open(p,'w').write(s.replace(a,b))
PY
t $1; git checkout -q -- $F; }
Z='             '
m version "same(word(0u), ConstantU32(state, BdaAbi::Version))," ""
m entry "same(word(2u), ConstantU32(state, sizeof(BdaAbi::Range)))," ""
m reserved "same(word(3u), ConstantU32(state, 0u))," ""
m aligned "same(Binary(state, spv::OpBitwiseAnd, u32, available, ConstantU32(state, 7u)), ConstantU32(state, 0u))," ""
m count "same(count, Binary(state, spv::OpShiftRightLogical, u32, available, ConstantU32(state, 3u)))," ""
m tablevalid "Select(state, u32, valid, count, ConstantU32(state, BdaTableInvalid))" "count"
git status --short --ignore-submodules | grep -v '^??'; echo HDRMUT DONE
