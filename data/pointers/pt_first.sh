#!/bin/bash
# when the first stage of the Pointers build is done: keep its driver library, run the new tests on every renderer
S=/tmp/claude-0/s/148478877255/scratchpad; P=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/bhmw6162c.output
until grep -q '^first' $P; do sleep 5; done; grep -q '^first 0' $P || { echo "first stage failed"; grep -m3 'error:' $S/wv/pt_build1.log; exit 1; }
U=$S/wmain/build/core/libs/libs/unpatched; mkdir -p $S/wv/p3_fix; cp $U/libSceAgcDriver.prx $U/libc.prx $U/libkernel.prx $S/wv/p3_fix/; md5sum $S/wv/p3_fix/libSceAgcDriver.prx | cut -c1-12
R='^(agc_driver_descriptor_web_faults|agc_shader_memory)$'
bash $S/wv/t.sh $S/wmain $S/mesa/lvp26.2.6.json pt_2626 "$R"; bash $S/wv/t.sh $S/wmain $S/mesa/lvp26.0.8.json pt_2608 "$R"; bash $S/wv/t.sh $S/wmain /usr/share/vulkan/icd.d/lvp_icd.json pt_2528 "$R"; bash $S/wv/t32.sh $S/wmain pt_32l "$R"
echo "PT FIRST DONE $(date -u +%H:%M)"
