#!/bin/bash
# usage: pr12_full.sh NAME ; image tests on the ts tree as it stands
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; B=build; RX='^agc_(bda|driver_(bda|native_depth_bda|address|buffer_load_after)|shader_memory|spirv_module)'
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cmake -S . -B $B > $S/f_$1.cm 2>&1; T=$(python3 /home/user/claude-context/data/scripts/agc_targets.py $B "$RX" 2>$S/f_$1.t); cat $S/f_$1.t
nice ninja -C $B $T > $S/f_$1.b 2>&1 || { echo "STOP build"; grep -m3 error: $S/f_$1.b; exit 1; }; echo "built $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"
ctest --test-dir $B -R "$RX" -j3 --timeout 300 -V > $S/f_$1.log 2>&1
python3 - $S/f_$1.log $1 <<'PY'
import re,sys
s=open(sys.argv[1],errors='replace').read(); r=re.findall(r'Test +#\d+: (\S+) \.*\s*(\*\*\*\w+|\s*Passed)',s)
bad=sorted(n for n,x in r if 'Passed' not in x and 'Skipped' not in x)
print(sys.argv[2],f"tests={len(r)} pass={sum('Passed' in x for _,x in r)} skip={sum('Skipped' in x for _,x in r)} fail={len(bad)} {' '.join(bad)} | VUID={s.count('VUID-')} layer={s.count('Insert instance layer \"VK_LAYER_KHRONOS_validation')}")
PY
echo "FULL $1 DONE $(date -u +%H:%M)"
