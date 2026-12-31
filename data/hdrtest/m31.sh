#!/bin/bash
# drop EmitBdaTableCheck from the real entry block, run BDA/flat/global/scalar tests, with and without
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; git checkout -q --detach local/hdr-tests || exit 1
sed "s/RX='[^']*'/RX='^agc_(.*bda.*|driver_flat.*|driver_global.*|driver_scalar.*)\$'/" $S/pr12_full.sh > $S/m31_full.sh
F=core/shader/recompiler/SpirvBackend/src/SpirvModuleEmitter.cpp; sed -i '/^    EmitBdaTableCheck(state);$/d' $F; git diff --stat --ignore-submodules | cat
bash $S/m31_full.sh m31mut; git checkout -q -- $F; bash $S/m31_full.sh m31ctl; echo M31 DONE
