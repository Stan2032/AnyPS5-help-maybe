#!/bin/bash
# when Skipped's full run is done: rerun everything that did not pass or skip, one at a time, without the time limit
S=/tmp/claude-0/s/148478877255/scratchpad; O=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/tasks/btn784tcg.output; L=$S/wv/full_skip_2626.log
until grep -q 'FULL full_skip_2626 DONE' $O; do sleep 15; done; tail -4 $O | cut -c1-300
export GALLIUM_OVERRIDE_CPU_CAPS=avx LP_NATIVE_VECTOR_WIDTH=256 MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 XDG_RUNTIME_DIR=$S/flip/xdg VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_ICD_FILENAMES=$S/mesa/lvp26.2.6.json
mkdir -p $S/wv/skip_alone; for t in $(grep -aE 'Test +#[0-9]+: ' $L | grep -avE ' Passed |\*\*\*Skipped' | sed -E 's/.*: (agc_[a-z0-9_]+|[a-z]+_[a-z0-9_]+) .*/\1/'); do
 echo "$t $(python3 /home/user/claude-context/data/scripts/run_one_untimed.py $S/wbase/build $t $S/wv/skip_alone/$t.log) VUID=$(grep -c VUID- $S/wv/skip_alone/$t.log) layer=$(grep -c 'Insert instance layer' $S/wv/skip_alone/$t.log)"; done
echo "SKIP AFTER DONE $(date -u +%H:%M)"
