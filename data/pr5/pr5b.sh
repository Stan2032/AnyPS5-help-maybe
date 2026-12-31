#!/bin/bash
# PR 5 on main: related tests with the change, then main's recompiler with the same tests
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; git checkout -q --detach local/pr5-on-main || exit 1
sed "s/RX='[^']*'/RX='^(agc_(.*bda.*|driver_flat.*|driver_global.*|driver_scalar.*|driver_buffer.*|shader_memory|spirv_module.*|.*written.*|.*resident.*)|shader_memory.*)\$'/" $S/pr12_full.sh > $S/pr5_full.sh
bash $S/pr5_full.sh pr5; git checkout -q upstream/main -- core/shader/recompiler/SpirvBackend; bash $S/pr5_full.sh pr5ctl; git checkout -q -f HEAD; git status --short --ignore-submodules | grep -v '^??'; echo PR5 DONE
