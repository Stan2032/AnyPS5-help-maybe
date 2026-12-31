#!/bin/bash
# mkfix BUILD MS : give a hard-linked copy of a build a stand-in relinker that emits the flip program
S=/tmp/claude-0/s/148478877255/scratchpad; b=$1; ms=$2
g++ -std=c++23 -O1 -I/tmp/claude-0/s/148478877255/scratchpad/real/out/1a5365d358dd/core/libs -I/tmp/claude-0/s/148478877255/scratchpad/real/out/1a5365d358dd/core/libs -DFRAME_MS=$ms $S/flip/flip2.cpp -o $b/flip_$ms -L$b/core/libs/libs -l:libSceVideoOut.prx '-Wl,-rpath,$ORIGIN/libs' -Wl,--allow-shlib-undefined || exit 1
cat > $b/fake.new <<END
#!/bin/bash
for last; do :; done
cp "$b/flip_$ms" "\$last"; chmod +x "\$last"; echo "stand-in relinker: flip program, $ms ms per frame"
END
chmod +x $b/fake.new; mv -f $b/fake.new $b/core/relinker/relinker
