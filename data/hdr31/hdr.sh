#!/bin/bash
# header-check change merged onto main 1a5365d358d: focused tests, main vs change, lavapipe 25.2.8, layer on
S=/tmp/claude-0/s/148478877255/scratchpad; O=$S/hdr_o; mkdir -p $O; cd $S/ts || exit 1; B=build
RX='^(agc_(.*bda.*|driver_buffer.*|driver_flat.*|driver_global.*|driver_scalar.*|shader_memory.*|shader_recompiler.*|driver_mesh.*|driver_tess.*|driver_geom.*|driver_vertex.*|driver_scratch.*|driver_split.*|driver_indirect.*)|shader_memory_decoder_tolerance)$'
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
for a in change:48fd1d4ccdc7 main:1a5365d358dd; do n=${a%%:*}; git checkout -q --detach ${a#*:} || { echo STOP; exit 1; }; git submodule update --init --recursive -q
 cmake -S . -B $B > $O/cm_$n.log 2>&1; T=$(python3 /home/user/claude-context/data/scripts/agc_targets.py $B "$RX" 2>$O/t_$n); cat $O/t_$n
 nice ninja -C $B $T > $O/b_$n.log 2>&1 || { echo "STOP build $n"; grep -m3 -A3 error: $O/b_$n.log | cut -c1-200; exit 1; }; echo "built $n $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"
 ctest --test-dir $B -R "$RX" -j3 --timeout 300 -V > $O/r_$n.log 2>&1
 python3 - $O/r_$n.log $n <<'PY'
import re,sys
s=open(sys.argv[1],errors='replace').read(); r=re.findall(r'Test +#\d+: (\S+) \.*\s*(\*\*\*\w+|\s*Passed)',s)
bad=sorted(n for n,x in r if 'Passed' not in x and 'Skipped' not in x)
print(sys.argv[2],f"tests={len(r)} pass={sum('Passed' in x for _,x in r)} skip={sum('Skipped' in x for _,x in r)} fail={len(bad)} {' '.join(bad)} | VUID={s.count('VUID-')} layer={s.count('Insert instance layer \"VK_LAYER_KHRONOS_validation')} notfound={s.count('was not found but was requested')}")
PY
done; echo "HDR FINISHED $(date -u +%H:%M)"
