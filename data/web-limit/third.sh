#!/bin/bash
# the two-candidates-overall rule: same seeds, new seeds on both builds, then 32 lanes, then longer programs
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/wl
until grep -q 'FIX2 DONE' /tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/bgdkty0pv.output; do sleep 3; done
I=$S/mesa/lvp26.2.6.json; JOBS=3
export JOBS
bash many.sh fix3 $I $S/wv/web3_fix 60 11 12 13 14 15; python3 sum.py base fix fix3 | cut -c1-230
bash many.sh base3n $I $S/wv/p3_fix 60 21 22 23; bash many.sh fix3n $I $S/wv/web3_fix 60 21 22 23; python3 sum.py base3n fix3n | cut -c1-230
STEPS=30,50 bash many.sh fix3long $I $S/wv/web3_fix 20 31 32 33; python3 sum.py fix3long | cut -c1-230
echo "THIRD DONE $(date -u +%H:%M)"
