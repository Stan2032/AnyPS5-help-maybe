#!/bin/bash
# Choice: build the 886 related tests at low priority
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/ts; B=$W/build
R='^agc_.*(descriptor|waterfall|image|sampl|shader_memory|texture|srt|bindless|lane|resource|heap)'
T=$(python3 /home/user/claude-context/data/scripts/agc_targets.py $B "$R" 2>$S/wv/ch_rel_t.txt); cat $S/wv/ch_rel_t.txt | cut -c1-200
nice -n 10 ninja -C $B -j2 $T > $S/wv/ch_rel_build.log 2>&1; r=$?; echo "related build $r $(date -u +%H:%M)"; grep -E '(: |^)(fatal )?error: ' $S/wv/ch_rel_build.log | head -3 | cut -c1-200
