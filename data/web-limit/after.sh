#!/bin/bash
# after the Evergate build: its own driver folder, then the same random seeds as the base, normal and heavy on reloads
S=/tmp/claude-0/s/148478877255/scratchpad; O=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/bximl3j2q.output
until grep -qE 'WEB EX DONE|build [1-9]' $O; do sleep 5; done; grep -q 'WEB EX DONE' $O || { echo "no build"; exit 1; }
mkdir -p $S/wv/web_fix; cp $S/ts/build/core/libs/libs/unpatched/{libSceAgcDriver,libc,libkernel}.prx $S/wv/web_fix/; cmp $S/wv/web_fix/libSceAgcDriver.prx $S/wv/p3_fix/libSceAgcDriver.prx > /dev/null && { echo "SAME LIBRARY"; exit 1; }; sha256sum $S/wv/{web_fix,p3_fix}/libSceAgcDriver.prx | cut -c1-12
bash $S/wl/many.sh fix $S/mesa/lvp26.2.6.json $S/wv/web_fix 60 11 12 13 14 15
python3 $S/wl/sum.py base fix; echo "AFTER DONE $(date -u +%H:%M)"
