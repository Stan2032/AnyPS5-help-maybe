#!/bin/bash
# mutation: drop EmitBdaTableCheck from the real entry block; which existing tests fail?
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/m28; B=build; cd /home/user/proto-denorm || exit 1
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
git checkout -q --detach upstream/main && git merge -q --no-edit origin/fix/shader-bda-header-check-once >/dev/null 2>&1 || { echo STOP merge; exit 1; }
F=core/shader/recompiler/SpirvBackend/src/SpirvModuleEmitter.cpp; sed -i '/^    EmitBdaTableCheck(state);$/d' $F; git diff --stat | cat
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json
R='^agc_(.*bda.*|driver_flat.*|driver_global.*|driver_scalar.*)$'
cmake -S . -B $B > $O/cm.log 2>&1; nice ninja -C $B $(python3 $S/agc_targets.py $B "$R" 2>/dev/null) > $O/b.log 2>&1 || { echo STOP build; grep -m2 error: $O/b.log; }
ctest --test-dir $B -R "$R" -j3 --timeout 120 > $O/mut.log 2>&1; grep -E 'tests passed|\*\*\*(Failed|Exception|Timeout)' $O/mut.log | cut -c1-110 | head -40
git checkout -q -f --detach upstream/main; git status --short --ignore-submodules | grep -v '^??'; echo "M28 FINISHED $(date -u +%H:%M)"
