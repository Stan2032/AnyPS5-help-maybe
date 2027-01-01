#!/bin/bash
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts || exit 1; B=build; M=$(git rev-parse upstream/main); P=$(git rev-parse local/pr5-now)
RX='^(agc_(.*bda.*|driver_flat.*|driver_global.*|driver_scalar.*|driver_buffer.*|shader_memory|spirv_module.*|.*written.*|.*resident.*)|shader_memory.*)$'
export GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation XDG_RUNTIME_DIR=$S/flip/xdg
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
git checkout -q --detach $P; git submodule update -q --init 2>&1 | tail -1
b(){ cmake -S . -B $B > $S/p5n/$1.cm 2>&1; nice ninja -C $B $(python3 /home/user/claude-context/data/scripts/agc_targets.py $B "$RX" 2>/dev/null) > $S/p5n/$1.b 2>&1 || { echo "STOP build $1"; grep -m3 error: $S/p5n/$1.b; exit 1; }; echo "built $1 $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"; }
t(){ VK_ICD_FILENAMES=$2 ctest --test-dir $B -R "$RX" -j3 --timeout 120 -V > $S/p5n/$1.log 2>&1; python3 - $S/p5n/$1.log $1 <<'PY'
import re,sys
s=open(sys.argv[1],errors='replace').read(); r=re.findall(r'Test +#\d+: (\S+) \.*\s*(\*\*\*[\w ]+|\s*Passed)',s); bad=sorted(n for n,x in r if 'Passed' not in x and 'Skipped' not in x)
print(sys.argv[2],f"tests={len(r)} pass={sum('Passed' in x for _,x in r)} skip={sum('Skipped' in x for _,x in r)} fail={len(bad)} {' '.join(bad)} | VUID={s.count('VUID-')} layer={s.count('Insert instance layer \"VK_LAYER_KHRONOS_validation')}")
PY
}
b pr5; t pr5_2626 $S/mesa/lvp26.2.6.json; t pr5_2528 /usr/share/vulkan/icd.d/lvp_icd.json
git checkout -q $M -- core/shader/recompiler/SpirvBackend; b ctl; t ctl_2626 $S/mesa/lvp26.2.6.json; git checkout -q -f HEAD
echo "TESTS DONE $(date -u +%H:%M)"
export WORK=$S/p5n/work REPO=$S/ts BUILD=$S/ts/build JOBS=3; mkdir -p $WORK; T=$S/bench/bench/compute-shader-cost; D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp
for v in pr5:$P main:$M; do git checkout -q --detach ${v#*:} || exit 1; cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > $S/p5n/h.cm 2>&1; bash $T/build_harness.sh ${v%%:*} > $S/p5n/h_${v%%:*}.log 2>&1 || { echo "STOP harness ${v%%:*}"; grep -m5 -E 'error|unknown target' $S/p5n/h_${v%%:*}.log; exit 1; }; tail -1 $S/p5n/h_${v%%:*}.log; done
cmp $WORK/pr5/libSceAgcDriver.prx $WORK/main/libSceAgcDriver.prx > /dev/null && echo "SAME BINARY"; git status --short --ignore-submodules | grep -v '^??'; echo "HARNESS DONE $(date -u +%H:%M)"
