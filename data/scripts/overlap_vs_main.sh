n=$1; cd /tmp/claude-0/s/148478877255/scratchpad/hdr
F="core/libs/prx/libSceAgcDriver/tests/cmake/agc_driver_image_table_tests.cmake core/libs/prx/libSceAgcDriver/tests/execution/BindlessImages.cpp core/libs/prx/libSceAgcDriver/tests/execution/HeapDrawPass.cpp core/libs/prx/libSceAgcDriver/tests/execution/ImageTable.cpp"
b=$(git merge-base upstream/main refs/ovl/$n 2>/dev/null) || { echo "#$n NOBASE"; exit; }
t=$(git diff --name-only $b refs/ovl/$n -- $F | xargs -r -n1 basename | tr '\n' ' '); [ -z "$t" ] && { echo "#$n -"; exit; }
ours=$(git merge-tree --write-tree --name-only 0b918c88752 refs/ovl/$n 2>/dev/null | grep '^CONFLICT' | grep -oE '(agc_driver_image_table_tests.cmake|BindlessImages.cpp|HeapDrawPass.cpp|ImageTable.cpp)$' | sort -u | tr '\n' ' ')
main=$(git merge-tree --write-tree --name-only upstream/main refs/ovl/$n 2>/dev/null | grep '^CONFLICT' | grep -oE '(agc_driver_image_table_tests.cmake|BindlessImages.cpp|HeapDrawPass.cpp|ImageTable.cpp)$' | sort -u | tr '\n' ' ')
echo "#$n touches: $t| conflicts with us: ${ours:-none} | with main already: ${main:-none}"
