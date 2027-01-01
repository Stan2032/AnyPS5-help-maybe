#!/bin/bash
# what each recompiler plans for a T# picked by a user-data condition: the case fails with the actual counts printed
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wmain; F=core/shader/recompiler/Optimization/src/ResourceTracker.cpp; T=core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp; cp $T $S/lc/ShaderMemory.keep.cpp
python3 - <<'PY'
import subprocess,re
p='core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp'; s=open(p).read()
out=subprocess.run(['python3','/tmp/claude-0/s/148478877255/scratchpad/lc/uni.py'],capture_output=True,text=True,check=True).stdout
arr=re.findall(r'std::uint32_t, \d+> (\w+)\{\n(.*?)\n\};',out,re.S)
a='void verifyDescriptorWebLaneChoice() {\n'; assert s.count(a)==1
s=s.replace(a,a+''.join(f'    try {{ RequireDescriptorArms({{\n{b.rstrip(",")}}}, 0x{0x63+i:x}000u, false, 1u, 1u, "probe {n}"); std::cerr << "PROBE {n}: one image, no fault buffer\\n"; }} catch (const std::exception& e) {{ std::cerr << "PROBE {n}: " << std::string(e.what()).substr(0, 300) << "\\n"; }}\n' for i,(n,b) in enumerate(arr)))
b='        require(plan->info.usesFaultBuffer == fault && plan->info.images.size() == images'
assert s.count(b)==1
s=s.replace(b,'        if (std::string(message).find("probe") != std::string::npos) std::cerr << "PLAN " << message << " fault " << plan->info.usesFaultBuffer << " images " << plan->info.images.size() << " samplers " << plan->info.samplers.size() << "\\n";\n'+b)
open(p,'w').write(s)
PY
grep -n 'RequireDescriptorArms(' $T | head -2 | cut -c1-200
for v in base strict take; do
  case $v in base) git show HEAD:$F > $F;; strict) cp $S/lc/ResourceTracker.strict.cpp $F;; take) sed 's/return !ValidateSource(descriptor, badDword);/static_cast<void>(ValidateSource(descriptor, badDword)); return true;/' $S/lc/ResourceTracker.strict.cpp > $F;; esac
  nice ninja -C build agc_shader_memory_tests > $S/lc/uni_$v.log 2>&1 || { echo "$v build failed"; grep -m3 error $S/lc/uni_$v.log | cut -c1-200; continue; }
  timeout 60 build/tests/agc_shader_memory_tests > $S/lc/uni_$v.txt 2>&1; echo "$v exit $?"; grep -E '^PLAN|^PROBE' $S/lc/uni_$v.txt | cut -c1-330
done
cp $S/lc/ResourceTracker.strict.cpp $F; cp $S/lc/ShaderMemory.keep.cpp $T; echo UNI DONE
