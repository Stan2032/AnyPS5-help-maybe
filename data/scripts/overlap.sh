#!/bin/bash
# overlap.sh OUTDIR: fetch every PR head in OUTDIR/prs.txt, list those not on main whose own diff touches our files; lines= counts changed lines naming our identifiers
O=$1; export O; cd /home/user/proto-denorm || exit 1
rm -f $O/spec_*; while read n h; do [ "$(git rev-parse -q --verify refs/remotes/upstream-pr/$n)" = $h ] || echo "+refs/pull/$n/head:refs/remotes/upstream-pr/$n"; done < $O/prs.txt > $O/specs
split -l 150 $O/specs $O/spec_; for f in $O/spec_*; do [ -s $f ] || continue; timeout 900 git fetch --no-tags -q upstream $(cat $f) || echo "FETCH FAIL $f $?"; done; rm -f $O/spec_*
one() { r=refs/remotes/upstream-pr/$1; git rev-parse -q --verify $r >/dev/null || { echo "MISSING $1"; return; }; git merge-base --is-ancestor $r upstream/main && return
 d=$(git diff upstream/main...$r -- '*ShaderResources.cpp' '*tests/Recorder.cpp' '*recorder_tests.cmake' '*CopySurfaceBytes.cpp' '*StorageFileWrite.cpp' '*store_over_untracked_tests.cmake' '*StoreOverUntracked.cpp' '*FlatApertureLdsBounds.cpp' '*FlatApertures.cpp' '*SpirvBdaLookup.cpp' '*BdaContracts.cpp' '*tests/BdaShader.cpp' 2>/dev/null); [ -z "$d" ] && return
 h=$(echo "$d" | grep -E '^[-+]' | grep -cE 'NoteUnwrittenDrawSnapshot|NO_COLLECT_MEMO|NO_IDLE_STORE|subgroupSize < 32|bdaTable|BdaTableInvalid|bda_table_count|pagetable'); echo "$1 lines=$h files=$(echo "$d" | grep -oE '^\+\+\+ b/.*' | xargs -n1 basename 2>/dev/null | tr '\n' ' ')"; }
export -f one; awk '{print $1}' $O/prs.txt | xargs -P2 -I{} bash -c 'one {}' | sort -t= -k2 -rn
echo "OVERLAP FINISHED $(date -u +%H:%M) of $(wc -l < $O/prs.txt)"
