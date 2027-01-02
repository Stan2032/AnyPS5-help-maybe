#!/bin/bash
# Evergate commit 2f8c48fc18c in the SPIRV-Tools ON tree: build, own tests on 4 renderers, full run, late tests alone
S=/tmp/claude-0/s/148478877255/scratchpad; W=$S/wmain; C=2f8c48fc18c; O=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/bqt7f5ble.output
until grep -q 'THIRD DONE' $O; do sleep 5; done
[ -z "$(git -C $W status --short --ignore-submodules | grep -v '^??')" ] || { echo "dirty tree"; exit 1; }
git -C $W checkout -q --detach $C || exit 1; echo "tree $(git -C $W rev-parse --short=11 HEAD)"
nice -n 5 ninja -C $W/build -j4 > $S/wl/full_build.log 2>&1; r=$?; echo "build $r $(date -u +%H:%M)"; grep -E '(: |^)(fatal )?error: ' $S/wl/full_build.log | head -5 | cut -c1-200; [ $r = 0 ] || exit 1
R='^(agc_driver_descriptor_web_faults|agc_shader_memory)$'
bash $S/wv/t.sh $W $S/mesa/lvp26.2.6.json webf_2626 "$R" & bash $S/wv/t.sh $W $S/mesa/lvp26.0.8.json webf_2608 "$R" & wait
bash $S/wv/t.sh $W /usr/share/vulkan/icd.d/lvp_icd.json webf_2528 "$R" & bash $S/wv/t32.sh $W webf_32l "$R" & wait
bash $S/wv/full.sh $W $S/mesa/lvp26.2.6.json full_web_2626
export GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json
for t in $(grep -aE 'Test +#[0-9]+: ' $S/wv/full_web_2626.log | grep -vE ' Passed |\*\*\*Skipped' | sed -E 's/.*: ([a-z0-9_]+) .*/\1/'); do timeout 400 python3 /home/user/claude-context/data/scripts/run_one_untimed.py $W/build $t $S/wv/alone_$t.log > $S/wv/alone_$t.out 2>&1; echo "alone $t $(tail -1 $S/wv/alone_$t.out) VUID $(grep -c VUID $S/wv/alone_$t.log)"; done
echo "WEB FULL DONE $(date -u +%H:%M)"
