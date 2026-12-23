#!/bin/bash
# PR 12's branch merged with today's main, table/image-store tests on two Mesas; local only, never pushed
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1
[ -z "$(git status --short | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git fetch -q upstream main || { echo "FETCH FAILED"; exit 1; }; echo "main $(git rev-parse --short=11 upstream/main)"
git checkout -q --detach origin/topic/shader-table-store-shared-texel && git merge --no-edit -q upstream/main || { echo "MERGE FAIL"; exit 1; }
git -c protocol.file.allow=always submodule update --init --recursive -q 2>&1 | grep -i fatal
cmake -S . -B build > $S/caps/p12_cmake.log 2>&1 || { echo "CMAKE FAIL"; exit 1; }
R='^(agc_shader_memory|agc_shader_disk_cache|agc_shader_lane_table|agc_shader_nested|agc_driver_nested|agc_driver_image_table|agc_driver_sampler_table|agc_driver_pointer_.*table)'
T=$(ctest --test-dir build -N -V -R "$R" 2>/dev/null | grep -oE 'Test command: [^ ]+' | sed 's|.*/tests/|tests/|; s|"||g' | grep '^tests/' | sort -u | tr '\n' ' '); echo "programs $(echo $T | wc -w)"
nice ninja -C build $T > $S/caps/p12_build.log 2>&1 || { echo "BUILD FAIL"; grep -m3 error: $S/caps/p12_build.log; exit 1; }
rm -f $S/q/suite_*.log; $S/q/suite.sh "$R" "PR 12 + main, table tests"
for n in 25.2.8 26.0.8; do o=$S/q/suite_$n.log; echo "  $n passed=$(grep -cE ' Passed ' $o) notrun=$(grep -c 'Not Run' $o)"; grep -E 'store_formats.*(Passed|Failed|Skipped)' $o | grep -E 'Test +#' | sed -E 's/ +/ /g' | cut -c1-110; done
git checkout -q topic/shader-table-store-shared-texel; [ -z "$(git status --short | grep -v '^??')" ] || echo DIRTY-after; echo done
