#!/bin/bash
# Choice on today's main + 34602: build its three test programs at low priority, then run them on every renderer
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/ts; B=$W/build
nice -n 15 cmake $B > $S/wv/ch_conf.log 2>&1; echo "configure $?"
nice -n 15 ninja -C $B -j2 tests/agc_driver_descriptor_web_faults_tests tests/agc_driver_waterfall_images_tests agc_shader_memory_tests > $S/wv/ch_build1.log 2>&1; r=$?; echo "first $r $(date -u +%H:%M)"; grep -m3 'error:' $S/wv/ch_build1.log | cut -c1-200; [ $r = 0 ] || exit 1
R='^(agc_driver_descriptor_web_faults|agc_shader_memory|agc_driver_waterfall_images.*)$'
bash $S/wv/t.sh $W $S/mesa/lvp26.2.6.json ch_2626 "$R"; bash $S/wv/t.sh $W $S/mesa/lvp26.0.8.json ch_2608 "$R"; bash $S/wv/t.sh $W /usr/share/vulkan/icd.d/lvp_icd.json ch_2528 "$R"; bash $S/wv/t32.sh $W ch_32l "$R"
echo "CHOICE FIRST DONE $(date -u +%H:%M)"
