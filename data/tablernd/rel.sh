#!/bin/bash
# all related tests of the rounding branch on upstream's pinned Mesa
S=/tmp/claude-0/s/148478877255/scratchpad; T=$S/ts; O=$S/rd; R='^(agc_|image_|shader_|spirv_).*(image|table|bindless|store|shader_memory|texture|swizzle|disk_cache|_by)'
while ! grep -qE 'ARMS DONE|STOP' $1; do sleep 5; done
X=$(python3 /home/user/claude-context/data/scripts/agc_targets.py $T/build "$R"); echo "targets $(echo $X | wc -w) head $(git -C $T log --oneline -1 | cut -c1-70)"
nice ninja -C $T/build -j3 $X > $O/b3.log 2>&1; echo "build $? $(date -u +%H:%M)"; grep -m3 'error:' $O/b3.log | cut -c1-200
bash $S/wv/t.sh $T $S/mesa/lvp26.2.6.json rd_related "$R"; grep -cE 'Not Run' $S/wv/rd_related.log; echo "REL DONE $(date -u +%H:%M)"
