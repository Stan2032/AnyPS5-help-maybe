#!/bin/bash
# second look at the held #29281 correction: tests, timing, per-dispatch counts with/without the fix
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1
[ -z "$(git status --short | grep -v '^??')" ] || { echo DIRTY; exit 1; }
FIX=$(git rev-parse HEAD); echo "head $(git log --oneline -1 | cut -c1-80)"
rm -f $S/q/suite_*.log; $S/q/suite.sh '^agc_(driver_|)(.*table_call.*|.*split_table.*)$' "table calls, PR head + main + fix"
for n in 25.2.8 26.0.8; do echo "  $n passed=$(grep -cE ' Passed ' $S/q/suite_$n.log) notrun=$(grep -c 'Not Run' $S/q/suite_$n.log)"; done
T=core/libs/prx/libSceAgcDriver/tests/SplitTableCall.cpp; G=core/shader/recompiler/ControlFlow/src/GraphBuilder.cpp
python3 $S/t29281b/bench.py && nice ninja -C build tests/agc_split_table_call_tests > $S/t29281b/bb.log 2>&1 || { echo "BENCH BUILD FAIL"; grep -m3 error: $S/t29281b/bb.log; }
for r in 1 2 3; do BENCH29281=1 build/tests/agc_split_table_call_tests 2>&1 | grep '^BENCH instr' | sed "s/^BENCH/run $r/"; done
git checkout -q -- $T
count(){ python3 - <<'P'
p='core/shader/recompiler/ControlFlow/src/GraphBuilder.cpp'; s=open(p).read()
for sig,tag in (('bool TableCallSitesMergeable(const RdnaProgram& program, std::span<const TableCall> calls, std::string& refusal) {\n','SITE'),):
    assert s.count(sig)==1; s=s.replace(sig,sig+'    std::fprintf(stderr, "COUNT %s\\n");\n'%tag)
import re
m=re.search(r'\nstd::optional<[A-Za-z]+> MergeTableCalls\([^{]*\{\n',s); assert m
s=s[:m.end()]+'    std::fprintf(stderr, "COUNT MERGE\\n");\n'+s[m.end():]
if '#include <cstdio>' not in s: s='#include <cstdio>\n'+s
open(p,'w').write(s)
P
 nice ninja -C build tests/agc_driver_split_table_call_driver_tests > $S/t29281b/cb.log 2>&1 || { echo "COUNT BUILD FAIL"; grep -m3 error: $S/t29281b/cb.log; }
 for t in two_sites two_sites_scc; do o=$S/t29281b/count_$1_$t.log
  GALLIUM_OVERRIDE_CPU_CAPS=avx ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_ICD_FILENAMES=$S/lvp2608_icd.json ctest --test-dir build -R "^agc_driver_split_table_call_driver_$t\$" -V > $o 2>&1
  echo "$1 $t: site checks=$(grep -c 'COUNT SITE' $o) merges=$(grep -c 'COUNT MERGE' $o) $(grep -oE '(Passed|Failed|Skipped)' $o | head -1)"; done; git checkout -q -- $G; }
count with-fix
git checkout -q --detach HEAD~1 && count without-fix
git checkout -q --detach $FIX; [ -z "$(git status --short | grep -v '^??')" ] || echo DIRTY-after; echo done
