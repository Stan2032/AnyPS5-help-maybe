#!/bin/bash
# ubuild.sh IMPL.cpp OUT : the unit test against one implementation
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/w28866; T=$W/core/shader/recompiler; O=$S/wl/v3/u
F="-std=c++23 -O2 -Wall -Wextra -Wno-reorder -Wno-class-memaccess -I$T -I$T/IntermediateRepresentation/include -I$T/Optimization/include -I$T/RdnaDecoder/include -I$T/ControlFlow/include"
for f in IrProgram IrValue IrBlock IrOpcode IrType GuestRegister; do [ $O/$f.o -nt $T/IntermediateRepresentation/src/$f.cpp ] || echo "$T/IntermediateRepresentation/src/$f.cpp $O/$f.o"; done | grep . | xargs -r -P 3 -L 1 bash -c "g++ $F -c \$0 -o \$1"
[ $O/test.o -nt $T/tests/LaneImplication.cpp ] || g++ $F -c $T/tests/LaneImplication.cpp -o $O/test.o || exit 1
g++ $F -c $1 -o $2.o && g++ $2.o $O/test.o $O/Ir*.o $O/GuestRegister.o -o $2
