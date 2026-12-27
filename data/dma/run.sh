#!/bin/bash
# is the flake a leftover queue item? print Outstanding() at the section start; then the one-line fix. Newest main, 26.0.8
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/flake2; cd /home/user/proto-denorm || exit 1; B=build-spvt; N=agc_driver_pipelined_dma_plan_verify
T=core/libs/prx/libSceAgcDriver/tests/execution/PipelinedDma.cpp
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git checkout -q --detach upstream/main; git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
b(){ cmake -S . -B $B > $O/cm.log 2>&1; nice ninja -C $B $(python3 $S/agc_targets.py $B "^$N\$" 2>/dev/null) > $O/b.log 2>&1 || { echo "BUILD FAIL $1"; git checkout -q -- $T; exit 1; }; }
r(){ rm -f $O/$1.[0-9]*; seq 150 | xargs -P4 -I{} bash -c "ctest --test-dir $B -R '^$N\$' --timeout 60 -V --output-log $O/$1.{} > /dev/null 2>&1"
python3 - $O $1 <<'PY'
import sys,glob,re,collections
O,a=sys.argv[1:]; c=collections.Counter(); v=layer=0
for f in glob.glob(f'{O}/{a}.[0-9]*'):
    s=open(f,errors='replace').read(); p='100% tests passed' in s and '(Skipped)' not in s
    m=re.search(r'PROBE left=(\d+)',s); v+=s.count('VUID-'); layer+='Insert instance layer "VK_LAYER_KHRONOS' in s
    e=re.search(r'\d+: (pipelined DMA: .*)',s); c[('pass' if p else 'FAIL','left='+m.group(1) if m else '-','' if p else (e.group(1)[:90] if e else '?'))]+=1
print(a,'runs',sum(c.values()),'layer',layer,'VUID',v); [print('   ',n,*k) for k,n in sorted(c.items())]
PY
}
python3 - $T <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); a="            static std::array<std::uint32_t, 16384> largeSource{};\n"; assert s.count(a)==1
open(p,'w').write(s.replace(a,'            std::fprintf(stderr, "PROBE left=%zu\\n", static_cast<std::size_t>(DrawPipeline::Queue0().Outstanding()));\n'+a))
PY
grep -q '<cstdio>' $T || sed -i '0,/#include </s//#include <cstdio>\n#include </' $T
b probe; echo "main $(git rev-parse --short=11 HEAD)"; r probe
git checkout -q -- $T
python3 - $T <<'PY'
import sys
p=sys.argv[1]; s=open(p).read(); a='            AgcDriverWaitIdle_nid_postfix();\n            check(std::ranges::all_of(elsewhere, [](std::uint32_t word) { return word == expandedWord; })'; assert s.count(a)==1
open(p,'w').write(s.replace(a,a.replace('AgcDriverWaitIdle_nid_postfix','WaitForEmptyQueue')))
PY
git diff > $O/fix.diff; b fix; r fix; r fixb
git checkout -q -- $T; echo "FLAKE2 FINISHED $(date -u +%H:%M)"
