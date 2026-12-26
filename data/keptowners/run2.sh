#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
git bisect start --first-parent 760e7e2d2c0 c46a73f -- core/libs/prx/libSceAgcDriver core/shader | tail -1; git bisect run $S/alloc/step.sh 2>&1 | grep -vE '^(Bisecting|running|\[)' ; git bisect log > $S/alloc/bisect.log; git bisect reset -q 2>/dev/null; git checkout -q --detach upstream/main; echo "ALLOC FINISHED $(date -u +%H:%M)"
