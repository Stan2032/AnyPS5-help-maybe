#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm
$S/alloc/fix.sh main
git checkout -q -b fix/agc-kept-owner-lookup upstream/main || exit 1
sed -i 's/if (open->keptOwners\.emplace(owner, bytes)\.second)/if (open->keptOwners.try_emplace(owner, bytes).second)/' core/libs/prx/libSceAgcDriver/Graphics/src/Recorder.cpp
$S/alloc/fix.sh fixed; echo "BOTH FINISHED $(date -u +%H:%M)"
