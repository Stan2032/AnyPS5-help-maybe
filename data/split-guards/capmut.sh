S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wbase; F=$W/core/shader/recompiler/Optimization/src/SrtWalker/SrtDescriptorEvaluation.cpp
m(){ python3 - "$F" "$S/wv/SDE.fix.cpp" "$2" "$3" <<'PY'
import sys
f,src,a,b=sys.argv[1:]; s=open(src).read(); assert s.count(a)==1,(s.count(a),a); open(f,'w').write(s.replace(a,b))
PY
ninja -C $W/build tests/agc_srt_failed_values_tests > $S/wv/capmut.log 2>&1 || { echo "$1: build failed"; grep -m2 error: $S/wv/capmut.log; return; }
out=$($W/build/tests/agc_srt_failed_values_tests 2>&1 | tail -1); echo "$1: $out" | cut -c1-230; }
m "never skipped (main)" "if (!skipped(read.read) && " "if ("
m "always skipped" "if (!skipped(read.read) && " "if (false && "
m "any skipped slot counts" "TNode::SrtRead(program, slot).Identity() == read" "true"
m "active slots count too" "activeFlat[offset] == 0u && TNode" "TNode"
cp $S/wv/SDE.fix.cpp $F; ninja -C $W/build tests/agc_srt_failed_values_tests > $S/wv/capmut.log 2>&1; echo "back to the fix: $($W/build/tests/agc_srt_failed_values_tests 2>&1 | tail -1)"; git -C $W diff --stat | tail -1
