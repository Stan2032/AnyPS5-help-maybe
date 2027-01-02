#!/bin/bash
# full.sh TREE ICD TAG : every graphics and shader test of TREE, 8 lanes, layer on, private fuzz programs left out
S=/tmp/claude-0/s/148478877255/scratchpad; T=$1; I=$2; G=$3; L=$S/wv/$G.log; RX='^(agc_|shader_|ir_|spirv_|scalar_|gcn_|image_|amd_)'
env GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$I ctest --test-dir $T/build -R "$RX" -E 'fuzz' -j3 --timeout 300 -V > $L 2>&1
python3 - $L $G <<'PY'
import re,sys
s=open(sys.argv[1],errors='replace').read(); r=re.findall(r'Test +#\d+: (\S+) \.*\s*(\*\*\*[\w ]+?|\s*Passed) +[\d.]+ sec',s)
bad=sorted(n+':'+x.strip('* ') for n,x in r if 'Passed' not in x and 'Skipped' not in x); tot=re.search(r'out of (\d+)',s)
print(sys.argv[2],f"tests={len(r)} of {tot and tot[1]} pass={sum('Passed' in x for _,x in r)} skip={sum('Skipped' in x for _,x in r)} other={len(bad)} {' '.join(bad)[:900]} | VUID={s.count('VUID-')} layer={s.count('Insert instance layer')}")
PY
echo "FULL $G DONE $(date -u +%H:%M)"
