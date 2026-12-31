#!/bin/bash
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; F=core/shader/recompiler/SpirvBackend/src/SpirvImageEmitter.cpp; T=core/libs/prx/libSceAgcDriver/tests/execution/ImageTable.cpp
python3 - <<'PY'
p='core/libs/prx/libSceAgcDriver/tests/execution/ImageTable.cpp'; s=open(p).read(); a='            for (std::size_t byte = 0; byte < direct.size(); ++byte) Require(direct[byte] == stored[byte], what'
assert s.count(a)==1
s=s.replace(a,'            if (const char* dump = std::getenv("STORE_DUMP")) { std::FILE* f = std::fopen(dump, "ab"); std::fwrite(stored.data(), 1, stored.size(), f); std::fwrite(direct.data(), 1, direct.size(), f); std::fclose(f); ++compared; continue; }\n'+a)
open(p,'w').write(s)
PY
export XDG_RUNTIME_DIR=$S/flip/xdg VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
D=$(mktemp -d $S/pr12dump.XXXX); echo "dump $D"
runs=""
for a in main pr12; do [ $a = main ] && git show 1a5365d358dd:$F > $F || cp $S/pr12_emit.cpp $F
 touch $F; ninja -C build agc_driver_image_table_tests > $S/pr12_cmp_$a.log 2>&1 || { echo "BUILD FAILED $a"; grep -m2 error: $S/pr12_cmp_$a.log; exit 1; }
 I=$(find build -name agc_driver_image_table_tests -type f | head -1); L=$(ldd $I | awk '/scratchpad.*ts\/build/{print $3}'); echo "$a libs: $(sha256sum $I $L | cut -c1-10 | tr '\n' ' ')"
 for m in formats formats-d16; do (STORE_DUMP=$D/$a.$m timeout 100 $I --store-$m > $D/$a.$m.log 2>&1; echo "$a $m rc=$? VUID=$(grep -c VUID- $D/$a.$m.log) $(tail -1 $D/$a.$m.log | cut -c1-120)") & done; wait; done
python3 - $D <<'PY'
import sys
d=sys.argv[1]
for m in ('formats','formats-d16'):
    a=open(f'{d}/pr12.{m}','rb').read(); b=open(f'{d}/main.{m}','rb').read(); n=len(a)//52//2
    t=lambda x,i:x[2*i*n:(2*i+1)*n]; r=lambda x,i:x[(2*i+1)*n:(2*i+2)*n]
    print(m,'bytes per store',n,'| table stores that differ main vs PR 12:',sum(t(a,i)!=t(b,i) for i in range(52)),'| direct stores that differ:',sum(r(a,i)!=r(b,i) for i in range(52)),'| table vs direct on main:',[i for i in range(52) if t(b,i)!=r(b,i)])
PY
echo CMPDONE
