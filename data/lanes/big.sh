#!/bin/bash
S=/tmp/claude-0/s/148478877255/scratchpad/wl/v3; cp $S/m3 $S/m3big
(for s in 1000001 1020001 1040001; do echo "MODEL_MASKS=1 $S/m3big $s 20000 300"; done; for s in 2000001 2020001 2040001; do echo "$S/m3big $s 20000 300"; done) | xargs -P 2 -I{} bash -c 'env {} 2>&1 | tail -1 | sed "s#^#{} : #"'
echo "BIG DONE $(date -u +%H:%M)"
