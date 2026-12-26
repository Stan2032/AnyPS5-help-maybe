#!/bin/bash
# what the driver receives (spec constants frozen + SpecializeSpirv): PR 9 before and after today's merge
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/grow; cd /home/user/proto-denorm || exit 1
T=core/libs/prx/libSceAgcDriver/tools/ShaderReplay.cpp
for v in new=1977f3a9bff old=8fff9a2f063; do l=${v%%=*}; r=${v#*=}
  [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
  git checkout -q --detach $r || exit 1; git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
  git merge-base --is-ancestor c7f9d8bd135 HEAD || python3 $S/replay_bda_patch.py || { echo "$l ABI PATCH FAIL"; git checkout -q -- .; exit 1; }
  python3 $O/hook2.py || { echo "$l HOOK FAIL"; git checkout -q -- .; exit 1; }
  cmake -S . -B build > $O/cm_$l.log 2>&1 && nice ninja -C build agc_shader_replay > $O/bl_$l.log 2>&1; rc=$?
  git diff --name-only; git checkout -q -- $T; [ $rc = 0 ] || { echo "$l BUILD FAIL $(grep -m2 error: $O/bl_$l.log)"; exit 1; }
  cp build/core/libs/prx/libSceAgcDriver/agc_shader_replay $O/replay_$l
  for q in $S/req28515/in/shader_217207ec00_failed.req $S/reqwdl/in/shader_e001c80100.prepare.req; do n=$(basename $q | cut -c1-17); mkdir -p $O/$l/$n; cp $q $O/$l/$n/c.req
    for f in default snap; do mkdir -p $O/$l/$n/$f; ( cd $O/$l/$n/$f && ANYPS5_NO_SHADER_CACHE=1 REPLAY_FREEZE=$f timeout 1500 $O/replay_$l --prepare --spv ../c.req > log 2>&1; echo "$l $n $f: $(grep -E 'SPIR-V words' log | tr -s ' ' | tr '\n' ';')" ) & done; done; wait
done
git checkout -q --detach 1977f3a9bff; echo "FROZ FINISHED $(date -u +%H:%M)"
