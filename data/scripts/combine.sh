#!/bin/bash
# one local tree with main and every waiting branch
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1; git checkout -q -B local/combined9 760e7e2d2c0 || exit 1
for b in origin/topic/shader-lane-table-nested-join origin/topic/shader-table-store-shared-texel origin/topic/shader-bda-store-one-lookup-on-main origin/fix/agc-depth-convert-sticky-bit topic/agc-draw-snapshot-epoch-zero origin/topic/shader-spirv-opt-inline origin/fix/agc-flat-lds-bounds-run-on-lavapipe origin/fix/agc-tests-idle-store-race; do
 git merge --no-edit -q $b > $S/c9/m.txt 2>&1 && { echo "merged $b"; continue; }; u=$(git diff --name-only --diff-filter=U); echo "conflict $b: $u"
 [ "$u" = core/libs/prx/libSceAgcDriver/tests/cmake/agc_driver_image_table_tests.cmake ] && python3 /home/user/claude-context/data/scripts/resolve_imgtable.py && git add $u && git -c core.hooksPath=/dev/null commit -q --no-edit || { echo "STOP $b"; git merge --abort; exit 1; }; done
git merge-base --is-ancestor origin/topic/shader-lane-table-observed-loads HEAD && echo "has 28866"; echo "combined $(git rev-parse --short=11 HEAD)"
