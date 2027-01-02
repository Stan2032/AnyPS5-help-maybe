#!/bin/bash
# junk.sh NAME LIBDIR : every junk mode through the seven hand cases
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wl
one() { out=$(JUNK=$1 RUNNER=$S/wl/fuzzjunk timeout 60 python3 hand.py $3 2>&1 | sed 's/EXCEPTION/EX/g' | cut -c1-230); printf '== %s %s\n%s\n' "$2" "${1:-none}" "$out" > junk_$2_${1:-none}.txt; }
for m in "" null unmapped range rubbish float random dangling zero; do one "$m" $1 $2 & while [ $(jobs -r | wc -l) -ge 3 ]; do wait -n; done; done; wait
