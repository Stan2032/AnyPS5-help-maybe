#!/bin/bash
# finished table-store module size: this PR, then #35010 alone, on the same main
S=/tmp/claude-0/s/148478877255/scratchpad; T=$S/ts; O=$S/rd; CT=f25a58c53bb149c7d6ec8b3dccd5a12d5e7126da
while ! grep -q 'REL DONE' $1; do sleep 10; done
obj=$(grep -oE -- '-o [^ ]+ShaderMemory.cpp.o' $O/cmds.txt | grep 'tests/ShaderMemory' | head -1 | cut -d' ' -f2); C=$(grep -E 'tests/ShaderMemory.cpp' $O/cmds.txt | grep -- ' -c ' | head -1); L=$(grep -E -- '-o [^ ]*agc_shader_memory_tests( |$)' $O/cmds.txt | head -1); src=$(echo "$C" | grep -oE -- '-c [^ ]+ShaderMemory.cpp' | cut -d' ' -f2); out=$(echo "$L" | grep -oE -- '-o [^ ]*agc_shader_memory_tests' | cut -d' ' -f2)
one(){ nice ninja -C $T/build -j3 agc_shader_memory_tests > $O/sz_$1.b 2>&1 || { echo "STOP $1"; grep -m3 error: $O/sz_$1.b; return; }; cd $T/build
nice bash -c "$(echo "$C" | sed -e "s#-c $src#-I$(dirname $src) -c $O/ShaderMemoryProbe.cpp#" -e "s#$obj#$O/Probe_$1.o#g")" 2>&1 | grep -E 'error' | head -3
nice bash -c "$(echo "$L" | sed -e "s#$obj#$O/Probe_$1.o#" -e "s#-o $out#-o $O/probe_$1#" -e 's/^: && //; s/ && :$//')" 2>&1 | tail -2 | cut -c1-200
cd $T; ANYPS5_NO_SHADER_CACHE=1 timeout 400 $O/probe_$1 > $O/probe_$1.log 2>&1; echo "$1 rc=$? $(grep PROBE $O/probe_$1.log)"; }
one fix; git -C $T checkout -q $CT -- core/shader; one ctl; git -C $T checkout -q HEAD -- core/shader; git -C $T status --short --ignore-submodules | grep -v '^??'; echo "SIZE DONE $(date -u +%H:%M)"
