#!/bin/bash
# per-dispatch counts over 10 dispatches, with and without b274971, on PR 29281's head + main
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1
FIX=2525977df65; BASE=4b27d808b4b; BACK=topic/shader-table-store-shared-texel
[ -z "$(git status --short | grep -v '^??')" ] || { echo DIRTY; exit 1; }
patch(){ python3 - <<'P'
g='core/shader/recompiler/ControlFlow/src/GraphBuilder.cpp'; s=open(g).read()
a='bool TableCallSitesMergeable(const RdnaProgram& program, std::span<const TableCall> calls, std::string& refusal) {\n'
b='std::optional<MergedTableCalls> MergeTableCalls(const RdnaProgram& program, std::span<const TableCall> calls, std::span<const TableCallee> callees, bool wholeProgram, std::string& refusal) {\n'
assert s.count(a)==1 and s.count(b)==1
s=s.replace(a,a+'    std::fprintf(stderr, "COUNT SITE\\n");\n').replace(b,b+'    std::fprintf(stderr, "COUNT MERGE\\n");\n    if (std::getenv("FORCE_REFUSE") != nullptr) { refusal = "forced"; return std::nullopt; }\n')
open(g,'w').write('#include <cstdio>\n#include <cstdlib>\n'+s)
d='core/libs/prx/libSceAgcDriver/tests/execution/SplitTableCallDriver.cpp'; s=open(d).read()
a='            AppendDispatch(packet, Address(callerBlock), userData);\n'; assert s.count(a)==1
open(d,'w').write(s.replace(a,'            for (int repeat = 0; repeat < 10; ++repeat) AppendDispatch(packet, Address(callerBlock), userData);\n'))
P
}
side(){ git checkout -q --detach $2 || return 1; patch || { echo "PATCH FAIL"; return 1; }
 nice ninja -C build tests/agc_driver_split_table_call_driver_tests > $S/t29281b/c10_$1.log 2>&1 || { echo "$1 BUILD FAIL"; grep -m3 error: $S/t29281b/c10_$1.log; git checkout -q -- core; return 1; }
 grep -q 'ShaderRegistry.cpp' $S/t29281b/c10_$1.log || echo "$1: ShaderRegistry.cpp was not rebuilt"
 for c in "two-sites:" "two-sites-scc:" "two-sites:FORCE_REFUSE=1"; do o=$S/t29281b/c10_$1.txt
  env ${c#*:} GALLIUM_OVERRIDE_CPU_CAPS=avx ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 APS5_NO_PIPELINE_JOURNAL=1 MESA_SHADER_CACHE_DISABLE=true VK_ICD_FILENAMES=$S/lvp2608_icd.json timeout 90 build/tests/agc_driver_split_table_call_driver_tests --${c%%:*} > $o 2>&1; rc=$?
  echo "$1 ${c%%:*} ${c#*:} rc=$rc site_checks=$(grep -c 'COUNT SITE' $o) merges=$(grep -c 'COUNT MERGE' $o) passed=$(grep -c 'driver test passed' $o)" | tee -a $S/t29281b/c10_sum.txt; done; git checkout -q -- core; }
: > $S/t29281b/c10_sum.txt
side without $BASE; side with $FIX
a=$(grep '^without two-sites  ' $S/t29281b/c10_sum.txt | grep -oE 'site_checks=[0-9]+' | cut -d= -f2); [ "${a:-0}" -ge 10 ] && echo "control valid: $a checks without the fix" || echo "CONTROL INVALID (${a:-none})"
git checkout -q $BACK; [ -z "$(git status --short | grep -v '^??')" ] || echo DIRTY-after; echo done
