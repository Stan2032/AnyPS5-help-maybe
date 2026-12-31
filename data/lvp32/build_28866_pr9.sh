#!/bin/bash
# build the lane/image-table tests of 28866 head, then PR 9 head, in two build folders of one worktree
S=/tmp/claude-0/s/148478877255/scratchpad; O=$S/l32; N=/home/user/claude-context/data/scripts; CO="-DANYPS5_LTO=OFF -DANYPS5_RELINKER_ONLY=OFF -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCMAKE_C_COMPILER_LAUNCHER=ccache"
cd /home/user/anyps5-help-maybe; [ -d $S/w28866 ] || git worktree add -q --detach $S/w28866 upstream-pr/28866 || exit 1
cd $S/w28866; RX='^(agc_driver_(image_table.*|waterfall.*|lane_.*|inactive_lane_read|narrow_subgroup.*|partial_wave.*|read_(first_)?lane.*|write_lane|lds_mask_waterfall|split_table_call.*|wave.*)|agc_shader_memory.*)$'
for a in 28866:upstream-pr/28866 pr9:origin/topic/shader-lane-table-nested-join; do n=${a%%:*}; git checkout -q --detach ${a#*:} || exit 1; git -c protocol.file.allow=always submodule update --init --recursive -q > $O/sub_$n.log 2>&1 || echo "submodule warning $n"
cmake -S . -B build-$n -G Ninja $CO > $O/cmake_$n.log 2>&1 || { echo "STOP cmake $n"; tail -5 $O/cmake_$n.log; exit 1; }
T=$(python3 $N/agc_targets.py build-$n "$RX" 2> $O/targets_$n.txt); cut -c1-160 $O/targets_$n.txt; nice ninja -C build-$n -j4 $T > $O/b_$n.log 2>&1 || { echo "BUILD ERRORS $n"; grep -m5 -E 'error:|FAILED' $O/b_$n.log; exit 1; }
ctest --test-dir build-$n -N -R "$RX" | grep -oE '#[0-9]+: .*' | sed 's/.*: //' > $O/list_$n.txt; echo "built $n $(git rev-parse --short=11 HEAD) $(date -u +%H:%M) tests $(wc -l < $O/list_$n.txt)"; done; echo "L32 BUILD DONE"
