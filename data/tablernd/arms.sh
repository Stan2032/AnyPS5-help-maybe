#!/bin/bash
# Rounding fix against #35010 on the same main: same test program, two driver builds
S=/tmp/claude-0/s/148478877255/scratchpad; T=$S/ts; O=$S/rd; CT=f25a58c53bb149c7d6ec8b3dccd5a12d5e7126da
while pgrep -f "ninja -C $T/build" > /dev/null; do sleep 5; done
nice ninja -C $T/build -j3 tests/agc_driver_image_table_tests core/libs/libs/unpatched/libSceAgcDriver.prx > $O/b1.log 2>&1 || { echo "STOP build fix"; grep -m4 'error:' $O/b1.log; exit 1; }
save(){ mkdir -p $O/$1; cp $T/build/core/libs/libs/unpatched/{libSceAgcDriver,libc,libkernel}.prx $O/$1/; }
save fix; echo "fix built $(date -u +%H:%M) $(git -C $T log --oneline -1 | cut -c1-60)"
git -C $T checkout -q $CT -- core/shader && nice ninja -C $T/build -j3 core/libs/libs/unpatched/libSceAgcDriver.prx > $O/b2.log 2>&1 || { echo "STOP build control"; grep -m4 'error:' $O/b2.log; exit 1; }
save ctl; git -C $T checkout -q HEAD -- core/shader; echo "control built $(date -u +%H:%M) $(git -C $T status --short --ignore-submodules | grep -vc '^??') files left changed"; cmp -s $O/fix/libSceAgcDriver.prx $O/ctl/libSceAgcDriver.prx && echo "STOP: both builds are the same"
one(){ # arm icd tag arg lanes
  env LD_LIBRARY_PATH=$O/$1 $( [ $5 = 8 ] && echo GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 || echo LP_NATIVE_VECTOR_WIDTH=1024 ) MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$2 timeout 300 $T/build/tests/agc_driver_image_table_tests $4 > $O/$1.$3$4.log 2>&1
  echo "$1 $3 $4 rc=$? layer=$(grep -c 'Insert instance layer' $O/$1.$3$4.log) VUID=$(grep -c VUID- $O/$1.$3$4.log) | $(grep -vE 'layer|LAYER' $O/$1.$3$4.log | tail -1 | cut -c1-210)"; }
for p in "$S/mesa/lvp26.2.6.json 2626 8" "$S/mesa/lvp26.0.8.json 2608 8" "/usr/share/vulkan/icd.d/lvp_icd.json 2528 8" "$S/mesa/lvp32l.json 32l 32"; do set -- $p
  for a in fix ctl; do (one $a $1 $2 --store-formats $3; one $a $1 $2 --store-formats-d16 $3) & done; wait; done; echo "ARMS DONE $(date -u +%H:%M)"
