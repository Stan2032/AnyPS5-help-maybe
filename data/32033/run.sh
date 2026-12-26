#!/bin/bash
# words of both game shaders with one main commit undone at a time (scratch, never pushed)
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/grow; cd /home/user/proto-denorm || exit 1
export ANYPS5_NO_SHADER_CACHE=1; R=build/core/libs/prx/libSceAgcDriver/agc_shader_replay
git checkout -q --detach origin/topic/shader-lane-table-nested-join; git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
w(){ timeout 900 $R --prepare $1 2>&1 | grep -E '^  (prepared|resource analysis)' | head -1 | grep -oE 'prepared: [0-9]+|resource.*' | cut -c1-90; }
m(){ nice ninja -j4 -C build agc_shader_replay > $O/b.log 2>&1 || { echo "$1: BUILD FAIL $(grep -m1 error: $O/b.log | cut -c1-160)"; return; }; w $S/req28515/in/shader_217207ec00_failed.req > $O/a & w $S/reqwdl/in/shader_e001c80100.prepare.req > $O/c; wait; echo "$1: 28515 $(cat $O/a) | WDL $(cat $O/c)"; }
m "all in"
for c in "$@"; do git revert -n $c > $O/rv.txt 2>&1 || { echo "$c: revert conflicts: $(git diff --name-only --diff-filter=U | xargs -n1 basename | tr '\n' ' ')"; git revert --abort 2>/dev/null; git reset -q --merge; continue; }
 m "without $(git log -1 --format='%h %s' $c | cut -c1-80)"; git revert --abort 2>/dev/null; git reset -q --merge; [ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }; done
echo "GROW FINISHED $(date -u +%H:%M)"
