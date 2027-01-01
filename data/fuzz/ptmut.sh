#!/bin/bash
# ptmut.sh COUNT SEED : how many wrong "yes" answers the truth check finds for each deliberately broken lane check
export S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/w28866; F=$W/core/shader/recompiler/Optimization/src/ResourceTracker.cpp; L=$W/core/shader/recompiler/Optimization/src/LaneImplication.cpp; T=$W/core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp
cp $F $S/wl/save/ptmut.rt.cpp; cp $L $S/wl/save/ptmut.li.cpp; cp $T $S/wl/save/ptmut.sm.cpp
python3 - <<'PY'
S='/tmp/claude-0/s/148478877255/scratchpad/'; p=S+'w28866/core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp'; s=open(p).read(); a='        if (argc == 2 && std::string_view(argv[1]) == "--lane-table-wave64-halves") {\n'; assert s.count(a)==1 and 'plan-programs' not in s; open(p,'w').write(s.replace(a,open(S+'wl/t/planmode.txt').read()+a))
PY
for m in none always_yes entry_ignored forget_low no_forget skip_an_edge once_per_block first_operand xor_as_or only_first_half wrong_side any_component all_equal nonzero_is_ones any_shift one_step_back; do
  cp $S/wl/save/ptmut.rt.cpp $F; cp $S/wl/save/ptmut.li.cpp $L
  python3 - $m <<'PY'
import sys
S='/tmp/claude-0/s/148478877255/scratchpad/'; m=sys.argv[1]; t=open(S+'wl/v3/mutate.py').read(); i=t.index('M={'); j=t.index('\n}\n',i)+3; ns={}; exec(t[i:j],ns); M=ns['M']
if m=='always_yes':
    p=S+'w28866/core/shader/recompiler/Optimization/src/ResourceTracker.cpp'; a,b='!LanesImply(m_program, *handle.Parent(), *observed, *reads[0].written)','false'
elif m!='none': p=S+'w28866/core/shader/recompiler/Optimization/src/LaneImplication.cpp'; a,b=M[m]
if m!='none': s=open(p).read(); assert s.count(a)==1,m; open(p,'w').write(s.replace(a,b))
PY
  nice ninja -C $W/build agc_shader_memory_tests > $S/wl/ptmut.build.log 2>&1 || { echo "$m: BUILD FAILED"; continue; }
  cp $W/build/tests/agc_shader_memory_tests $S/wl/t/pp.$m; J=3 bash $S/fz/ptrun.sh mut.$m pp.$m $1 2 $2 > $S/wl/ptmut.$m.txt 2>&1
  echo "$m: wrong yes $(tail -1 $S/wl/ptmut.$m.txt | grep -oE '[0-9]+$') of $(grep -oE "'table / [a-z ]+': [0-9]+" $S/wl/ptmut.$m.txt | awk -F': ' '{n+=$2} END{print n}') tables; $(for g in lw wf valid; do echo -n "$g $(cat $S/wl/ptr.mut.$m.$g.*.txt | grep -c UNSOUND) "; done)"; [ $m = none ] || rm $S/wl/t/pp.$m
done
cp $S/wl/save/ptmut.rt.cpp $F; cp $S/wl/save/ptmut.li.cpp $L; cp $S/wl/save/ptmut.sm.cpp $T; git -C $W status --short --ignore-submodules | grep -v '^??'; echo PTMUT DONE $(date -u +%H:%M)
