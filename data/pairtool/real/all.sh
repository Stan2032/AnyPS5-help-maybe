#!/bin/bash
S=/tmp/claude-0/s/148478877255/scratchpad
for t in "equal1 m20 c20" "slower10 m20 c22" "equal2 m20 c20" "equal3 m20 c20"; do set -- $t; s=$(date +%s); script -qefc "bash $S/pair/trial.sh $1 $2 $3" $S/pair/t_$1.log > /dev/null 2>&1 < /dev/null; echo "$1 rc=$? $(( $(date +%s) - s )) s"; r=$(ls $S/pair/out_$1/result-*/report.md 2>/dev/null | tail -1); [ -n "$r" ] && grep -E 'separate|overlap' "$r" | cut -c1-200 | head -8; done; echo TRIALS DONE
