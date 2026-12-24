#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/noskip; cd /home/user/proto-denorm || exit 1; git checkout -q --detach local/pr4 && git log --oneline -1; cmake -S . -B build > $O/p4_cmake.log 2>&1 || { echo CMAKE STOP; exit 1; }
export ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true GALLIUM_OVERRIDE_CPU_CAPS=avx; T=tests/agc_driver_recorder_tests
b(){ nice ninja -C build $T > $O/p4_$1.log 2>&1 || { echo "BUILD STOP $1"; grep -m3 error: $O/p4_$1.log; exit 1; }; }
R=$(python3 -c "
import re;s=open('build/CTestTestfile.cmake').read() if 0 else ''
"); L=$(grep -rhoE 'add_test\(\[?=*\[?[A-Za-z0-9_]+\]?=*\]? "[^"]*agc_driver_recorder_tests"' build --include=CTestTestfile.cmake | grep -oE 'agc_[a-z0-9_]+' | grep -v '^agc_driver_recorder_tests$' | sort -u | paste -sd'|'); echo "$(echo "$L" | tr '|' '\n' | wc -l) recorder tests"
r(){ for p in 26.0.8:$S/lvp2608_icd.json 26.2.6:$S/lvp2626_icd.json; do o=$O/p4_$1_${p%%:*}.log; VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "^($L)\$" -j4 --timeout 200 > $o 2>&1; echo "$1 ${p%%:*}: $(grep -cE ' Passed ' $o) pass, $(grep -cE '\*\*\*Skipped' $o) skip, bad: $(grep -E '^\s+[0-9]+ - .*\((Failed|SEGFAULT|Timeout|Not Run)' $o | awk '{print $3}' | tr '\n' ' ')"; done; }
b fix; r pr4
git checkout -q 2ed5421fbcd -- core/libs/prx/libSceAgcDriver/Graphics/src/ShaderResources.cpp; b control; r control; git checkout -q local/pr4 -- core/libs/prx/libSceAgcDriver/Graphics/src/ShaderResources.cpp; git status --short --ignore-submodules | grep -v '^??'; echo finished
