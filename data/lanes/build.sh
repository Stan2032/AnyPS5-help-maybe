#!/bin/bash
# build.sh IMPL.cpp OUT
S=/tmp/claude-0/s/148478877255/scratchpad; T=$S/ts/core/shader/recompiler; O=$S/wl/v3/obj; mkdir -p $O
F="-std=c++23 -O2 -g1 -Wall -Wextra -I$S/wl/v3/inc -I$T -I$T/IntermediateRepresentation/include -I$T/Optimization/include -I$T/RdnaDecoder/include -I$T/ControlFlow/include -I$S/ts/core -I$S/ts"
mkdir -p $S/wl/v3/inc/Optimization; cp $S/wl/v3/LaneImplication.hpp $S/wl/v3/inc/Optimization/
for f in IrProgram IrValue IrBlock IrOpcode IrType GuestRegister; do [ $O/$f.o -nt $T/IntermediateRepresentation/src/$f.cpp ] || echo "$T/IntermediateRepresentation/src/$f.cpp $O/$f.o"; done | grep . | xargs -r -P 4 -L 1 bash -c "g++ $F -c \$0 -o \$1"
[ $O/model.o -nt $S/wl/v3/model.cpp ] || g++ $F -c $S/wl/v3/model.cpp -o $O/model.o || exit 1
g++ $F -c $1 -o $2.o && g++ $2.o $O/model.o $O/Ir*.o $O/GuestRegister.o -o $2
