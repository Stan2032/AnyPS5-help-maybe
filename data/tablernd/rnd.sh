#!/bin/bash
# rounding fix: all image tests, control = channel fix's recompiler, then size
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; git checkout -q --detach local/table-store-rounding || exit 1; bash $S/pr12_full.sh rnd
git checkout -q fix/shader-table-store-dst-sel -- core/shader; bash $S/pr12_full.sh rndctl; grep -hE 'store formats:' $S/f_rndctl.log | cut -c1-220
git checkout -q -f HEAD; bash $S/size.sh; echo RND DONE
