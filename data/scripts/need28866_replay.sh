#!/bin/bash
# Same question, with the old captures' BDA ABI version lifted to the current one (replay tool only, never committed)
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/need; cd /home/user/proto-denorm || exit 1; B=build; M=$(git rev-parse upstream/main); R=$B/core/libs/prx/libSceAgcDriver/agc_shader_replay; T=core/libs/prx/libSceAgcDriver/tools/ShaderReplay.cpp
[ "$(git branch --show-current)" = local/need ] && [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP tree"; exit 1; }
for c in main: 21776:upstream-pr/21776 28866:upstream-pr/28866 pr9:origin/topic/shader-lane-table-nested-join; do n=${c%%:*}; r=${c#*:}
 git checkout -q -B local/need $M || { echo "STOP checkout"; exit 1; }; [ -z "$r" ] || git merge -q --no-edit $r > /dev/null 2>&1 || { echo "$n CONFLICT"; git merge --abort; continue; }
 python3 $S/replay_bda_patch.py > $O/p_$n.txt 2>&1; git diff --quiet -- $T && { echo "$n: patch did nothing"; cat $O/p_$n.txt; continue; }
 rm -f $R; nice ninja -j4 -C $B agc_shader_replay > $O/b2_$n.log 2>&1 || { echo "$n BUILD FAILED"; grep -m2 error: $O/b2_$n.log; git checkout -q -- $T; continue; }
 git checkout -q -- $T
 for q in $S/req28515/in/shader_217207ec00_failed.req $S/reqwdl/in/shader_e001c80100.prepare.req; do k=$(basename $q | cut -c1-17); ANYPS5_NO_SHADER_CACHE=1 timeout 1200 $R --prepare $q > $O/r2_${n}_$k.log 2>&1; echo "$n $k rc=$? $(grep -E '^  (prepared|resource analysis|prepare failed)' $O/r2_${n}_$k.log | head -1 | cut -c1-130)"; done
done
git status --short --ignore-submodules | grep -v '^??'; echo "NEED2 FINISHED $(date -u +%H:%M)"
