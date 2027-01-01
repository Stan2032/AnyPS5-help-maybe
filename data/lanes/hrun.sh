#!/bin/bash
# hrun.sh: the same programs with #28866's own proof (hhead) and the general check (hnew), addresses fixed, a fingerprint of every module to a file
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/fz; O=$S/wl/h; mkdir -p $O; I=$S/mesa/lvp32l.json; B=$S/ts/build/tests/agc_driver_fuzz_tables_tests
one(){ tag=$1; v=$2; shift 2; rm -f $O/$tag.$v.txt; LD_LIBRARY_PATH=$S/wl/$v APS5_HASH_FILE=$O/$tag.$v.txt timeout 1500 setarch -R "$@" > $O/$tag.$v.log 2>&1; echo "$tag $v rc=$? $(date -u +%H:%M)"; }
export -f one; export S O I B
( for v in hhead hnew; do
    for w in 32 64; do for s in 900 901; do echo "wf$w-$s $v python3 wf.py $B $s 60 $I $w"; done
      for st in sc llvm; do echo "lwb$w-$st $v python3 llvmw.py $B h$v$st $I $w 1 2 {\"style\":\"$st\",\"place\":\"before\"}"; done
      echo "lw$w $v python3 llvmw.py $B h$v $I $w 3 2"; for g in lw wf; do echo "scr$w-$g $v python3 scramble.py $B h$v $I $w 2 100 $g"; done; done
    echo "pick32 $v python3 pick2.py $B $I 32 9 4 -m"; done ) | nice xargs -P 3 -d '\n' -I{} bash -c 'set -f; one {}'
for v in hhead hnew; do rm -f $O/plan.$v.txt; (export GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json LD_LIBRARY_PATH=$S/wl/$v APS5_HASH_FILE=$O/plan.$v.txt; timeout 600 setarch -R $S/wl/$v/agc_shader_memory_tests > $O/plan.$v.log 2>&1; echo "plan $v rc=$?"); done
for f in $O/*.hhead.txt; do t=$(basename $f .hhead.txt); python3 $S/lc/hcmp.py $f $O/$t.hnew.txt $t; done
echo HRUN DONE
