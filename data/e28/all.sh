#!/bin/bash
O=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad/e28; cd /home/user/proto-denorm || exit 1
git checkout -q --detach $(cat $O/main); bash $O/pr4.sh > $O/pr4.txt 2>&1; git checkout -q -- core; git checkout -q --detach $(cat $O/main); bash $O/race.sh > $O/race.txt 2>&1; git checkout -q -- core; git checkout -q --detach $(cat $O/main); bash $O/flat.sh > $O/flat.txt 2>&1
git checkout -q -- core; git checkout -q local/combined11; cat $O/pr4.txt $O/race.txt $O/flat.txt; echo "E28 FINISHED $(date -u +%H:%M)"
