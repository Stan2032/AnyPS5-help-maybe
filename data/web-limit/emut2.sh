#!/bin/bash
# Evergate: break each safeguard of 2f8c48fc18c once in wbase, rebuild, run its two tests; the tree is restored at the end
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wbase; F=core/shader/recompiler/Optimization/src/ResourceTracker.cpp; C=fix/shader-descriptor-web-limit
env0(){ env GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json timeout 200 "$@"; }
one(){ nice -n 6 ninja -C $W/build -j${J:-3} core/libs/libs/unpatched/libSceAgcDriver.prx agc_driver_descriptor_web_faults_tests agc_shader_memory_tests > $S/wl/emut_$1.log 2>&1 || { echo "$1: BUILD FAILED $(grep -m1 -E 'error: ' $S/wl/emut_$1.log | cut -c1-160)"; return; }
  env0 $W/build/tests/agc_driver_descriptor_web_faults_tests > $S/wl/emut_$1.web 2>&1; a=$?
  env0 setarch -R $(find $W/build -name agc_shader_memory_tests -type f | head -1) > $S/wl/emut_$1.plan 2>&1; b=$?
  echo "$1: execution $a, plan $b | $(grep -ahE 'descriptor web faults: |descriptor Phi: ' $S/wl/emut_$1.web $S/wl/emut_$1.plan | head -1 | cut -c1-170)"; }
mut(){ git -C $W checkout -q $C -- $F; python3 - "$W/$F" "$2" "$3" <<'PY' || { echo "$1: NOT APPLIED"; return; }
import sys
p,a,b=sys.argv[1:]; s=open(p).read(); a=a.encode().decode('unicode_escape'); b=b.encode().decode('unicode_escape')
if s.count(a)!=1: print(s.count(a),a[:80]); sys.exit(1)
open(p,'w').write(s.replace(a,b))
PY
  one $1; }
one unchanged
mut onlysecond 'for (std::size_t dword = 1u; dword < handles[slot]->ArgumentCount(); dword++) {\n                whole' 'for (std::size_t dword = 1u; dword < 2u; dword++) {\n                whole'
mut lastword 'for (std::size_t dword = 1u; dword < handles[slot]->ArgumentCount(); dword++) {\n                whole' 'for (std::size_t dword = 1u; dword + 1u < handles[slot]->ArgumentCount(); dword++) {\n                whole'
mut nofolded '            mixed = combine(IrOpcode::LogicalOr, mixed, compare(&first, &m_builder.Constant(DescriptorWeb::foldedArm)));\n' ''
git -C $W checkout -q $C -- $F; echo "EMUT2 DONE $(date -u +%H:%M)"
