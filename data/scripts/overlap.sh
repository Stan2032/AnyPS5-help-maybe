#!/bin/bash
# fetch every PR head from $1 up, list those whose own diff touches our files or lines
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/e27; cd /home/user/proto-denorm || exit 1
awk '{print "+refs/pull/"$1"/head:refs/remotes/upstream-pr/"$1}' $O/prs.txt > $O/specs
split -l 150 $O/specs $O/spec_
for f in $O/spec_*; do timeout 900 git fetch --no-tags -q upstream $(cat $f) || echo "FETCH FAIL $f $?"; done; rm -f $O/spec_*
one() { r=refs/remotes/upstream-pr/$1; git rev-parse -q --verify $r >/dev/null || { echo "MISSING $1"; return; }; git merge-base --is-ancestor $r upstream/main && return
 d=$(git diff upstream/main...$r -- '*ShaderResources.cpp' '*tests/Recorder.cpp' '*recorder_tests.cmake' '*CopySurfaceBytes.cpp' '*StorageFileWrite.cpp' '*store_over_untracked_tests.cmake' '*StoreOverUntracked.cpp' 2>/dev/null); [ -z "$d" ] && return
 h=$(echo "$d" | grep -E '^[-+]' | grep -cE 'NoteUnwrittenDrawSnapshot|NO_COLLECT_MEMO|NO_IDLE_STORE'); echo "$1 lines=$h files=$(echo "$d" | grep -oE '^\+\+\+ b/.*' | xargs -n1 basename 2>/dev/null | tr '\n' ' ')"; }
export -f one; awk '{print $1}' $O/prs.txt | xargs -P4 -I{} bash -c 'one {}' | sort -t= -k2 -rn
echo "OVERLAP FINISHED $(date -u +%H:%M) of $(wc -l < $O/prs.txt)"
