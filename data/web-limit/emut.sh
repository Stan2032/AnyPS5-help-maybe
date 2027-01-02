#!/bin/bash
# Evergate: break each safeguard of 2f8c48fc18c once in wbase, rebuild, run its two tests; the tree is restored at the end
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wbase; F=core/shader/recompiler/Optimization/src/ResourceTracker.cpp; C=2f8c48fc18c
[ -z "$(git -C $W status --short --ignore-submodules | grep -v '^??')" ] || { echo "dirty tree"; exit 1; }
git -C $W checkout -q $C -- core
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
mut nofault '        EmitDescriptorFault(inst, *mixed, *live.Argument(0), *live.Argument(1));\n\n        const std::size_t samplers' '        static_cast<void>(live);\n\n        const std::size_t samplers'
mut onlysecond 'for (std::size_t dword = 1u; dword < handles[slot]->ArgumentCount(); dword++) {\n                whole' 'for (std::size_t dword = 1u; dword < 2u; dword++) {\n                whole'
mut lastword 'for (std::size_t dword = 1u; dword < handles[slot]->ArgumentCount(); dword++) {\n                whole' 'for (std::size_t dword = 1u; dword + 1u < handles[slot]->ArgumentCount(); dword++) {\n                whole'
mut nofolded '            mixed = combine(IrOpcode::LogicalOr, mixed, compare(&first, &m_builder.Constant(DescriptorWeb::foldedArm)));\n' ''
mut one 'if (armCount < 2u) {' 'if (armCount < 1u) {'
mut limit 'if (armCount == 0u || armCount > DescriptorWeb::maxArms) {' 'if (armCount == 0u) {'
mut strict 'if (web.exhausted && !StrictDescriptorWebs() && SplitDescriptorOrigins' 'if (web.exhausted && SplitDescriptorOrigins'
mut always 'if (web.exhausted && !StrictDescriptorWebs() && SplitDescriptorOrigins' 'if (!StrictDescriptorWebs() && SplitDescriptorOrigins'
mut offset 'return known.byte == origin.byte && (known.pointer' 'return (known.pointer'
mut partial '            std::erase_if(origins, [&](const DescriptorOrigin& origin) { return origin.dwords.size() != dword + 1u; });\n' ''
mut swapped 'return slot == 0u ? arm / samplers : arm % samplers;' 'return slot == 1u ? arm / samplers : arm % samplers;'
mut dropped '        m_droppedValues = true;\n        ReplaceWithArmCopies(inst, handles, split, handleCount, conditions, true, [&](std::uint32_t arm, std::uint32_t slot, std::size_t dword) {\n            return Rematerialize(origins' '        ReplaceWithArmCopies(inst, handles, split, handleCount, conditions, true, [&](std::uint32_t arm, std::uint32_t slot, std::size_t dword) {\n            return Rematerialize(origins'
git -C $W checkout -q HEAD -- core; nice -n 6 ninja -C $W/build -j3 core/libs/libs/unpatched/libSceAgcDriver.prx agc_driver_descriptor_web_faults_tests agc_shader_memory_tests > $S/wl/emut_restore.log 2>&1; echo "restored $? dirty $(git -C $W status --short --ignore-submodules | grep -vc '^??')"; echo "EMUT DONE $(date -u +%H:%M)"
