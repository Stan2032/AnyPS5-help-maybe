#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm; F=core/shader/recompiler/SpirvBackend/src/SpirvImageEmitter.cpp
T="tests/agc_driver_image_table_tests tests/agc_shader_memory_tests"
m(){ ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json build/tests/agc_shader_memory_tests > $S/caps/q/c_mem_$1.log 2>&1; echo "$1 shader_memory rc=$? $(grep -iE 'image table registration|FAIL' $S/caps/q/c_mem_$1.log | tail -1 | cut -c1-200)"; }
f(){ VK_ICD_FILENAMES=$S/lvp2608_icd.json GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 timeout 60 build/tests/agc_driver_image_table_tests $2 > $S/caps/q/c_fmt_$1.log 2>&1; echo "$1 $2 rc=$? $(grep 'store formats' $S/caps/q/c_fmt_$1.log | tail -1 | cut -c1-200)"; }
cmake -S . -B build > /dev/null 2>&1
b(){ nice ninja -C build $T > $S/caps/bc_$1.log 2>&1; echo "$1 build=$?"; }
b fix; m fix; f fix --store-formats; f fix --store-formats-d16
git show upstream/main:$F > $F; git show upstream/main:core/shader/recompiler/SpirvBackend/include/SpirvBackend/SpirvEmitterState.hpp > core/shader/recompiler/SpirvBackend/include/SpirvBackend/SpirvEmitterState.hpp
b mainshader; m mainshader; f mainshader --store-formats
git checkout -q -- core/shader
python3 -I - <<'P'
p='/home/user/proto-denorm/core/shader/recompiler/SpirvBackend/src/SpirvImageEmitter.cpp'; s=open(p).read()
a='        incoming.insert(incoming.end(), {texelOf(*conversion.mode), state.currentLabel});'
assert s.count(a)==1
s=s.replace(a,'        auto wrong = *conversion.mode; if (wrong.conversionFormat == IrBufferFormat::Format10_11_11Float) wrong.conversionFormat = IrBufferFormat::Format11_11_10Float;\n        incoming.insert(incoming.end(), {texelOf(wrong), state.currentLabel});')
open(p,'w').write(s)
P
b wrong; f wrong --store-formats
git checkout -q -- core/shader; b fix2; git status --short | grep -v '^??'
echo done
