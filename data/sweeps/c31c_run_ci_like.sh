#!/bin/bash
# full graphics sweep: main 496b2139908 + PR 5 + header fix + channel fix + rounding + PR 12; failures alone x3, then on plain main. Mesa 26.2.6, LLVM 20, the version tools/ci_lavapipe.sh pins, SPIRV-Tools ON
CO='-DANYPS5_LTO:BOOL=OFF -DANYPS5_RELINKER_ONLY:BOOL=OFF -DBUILD_TESTING:BOOL=ON -DCMAKE_BUILD_TYPE:STRING=Release -DCMAKE_CXX_COMPILER:FILEPATH=/usr/bin/c++ -DCMAKE_CXX_COMPILER_LAUNCHER:UNINITIALIZED=ccache -DCMAKE_C_COMPILER:FILEPATH=/usr/bin/cc -DCMAKE_C_COMPILER_LAUNCHER:UNINITIALIZED=ccache '
S=/tmp/claude-0/s/148478877255/scratchpad; O=$S/c31c; cd $S/ts || exit 1; B=build-on; N=/home/user/claude-context/data/scripts; M=496b2139908
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=/tmp/claude-0/s/148478877255/scratchpad/mesa/lvp26.2.6.json VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation XDG_RUNTIME_DIR=$S/flip/xdg
RX="^(agc_.*|shader_[a-z0-9_]*|ir_[a-z_]*|spirv_[a-z_]*|descriptor_layout_limits|scalar_[a-z0-9_]*|(buffer|global)_atomic_csub_translation)\$"
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
b(){ git -c protocol.file.allow=always submodule update --init --recursive -q > $O/sub_$2.log 2>&1 || echo "submodule warning $2"; cmake -S . -B $B -G Ninja $CO -DANYPS5_ENABLE_SPIRV_TOOLS=ON > $O/cmake_$2.log 2>&1 || { echo "STOP cmake $2"; exit 1; }; T=$(python3 $N/agc_targets.py $B "$1" 2> $O/targets_$2.txt); cut -c1-200 $O/targets_$2.txt; nice ninja -j4 -k 0 -C $B $T > $O/b_$2.log 2>&1 || { echo "BUILD ERRORS $2"; grep -E 'FAILED:|error:' $O/b_$2.log | head -6 | cut -c1-240; }; echo "built $2 $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"; }
fl(){ sed -n '/The following tests FAILED/,$p' $1 | grep -E '^\s+[0-9]+ - ' | awk '{print $3}'; }
solo(){ for t in $(cat $O/failed); do r=""; for i in 1 2 3; do ctest --test-dir $B -R "^$t\$" --timeout 600 --output-on-failure > $O/solo_$1_$t.$i.log 2>&1; if grep -q '\*\*\*Skipped' $O/solo_$1_$t.$i.log; then r="$r skip"; elif grep -q ' Passed ' $O/solo_$1_$t.$i.log; then r="$r ok"; else r="$r FAIL"; fi; done; echo "  $1 $t:$r"; done; }
git checkout -q --detach local/combined31; b "$RX" ours
ctest --test-dir $B -R "$RX" -j4 --timeout 300 --output-on-failure > $O/run.log 2>&1; fl $O/run.log > $O/failed
echo "sweep $(date -u +%H:%M): pass=$(grep -cE ' Passed ' $O/run.log) skip=$(grep -cE '\*\*\*Skipped' $O/run.log) fail=$(wc -l < $O/failed) VUID=$(grep -c 'VUID-' $O/run.log)"; cat $O/failed
solo ours; if [ -s $O/failed ]; then git checkout -q --detach $M; b "^($(paste -sd'|' $O/failed))\$" main; solo main; git checkout -q --detach local/combined31; fi
echo "C31C FINISHED $(date -u +%H:%M)"
