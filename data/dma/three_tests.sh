#!/bin/bash
# all three tests that use the file, main vs the branch, 4 at once, layer requested; then conventions
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/flake3; cd /home/user/proto-denorm || exit 1; B=build-spvt
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=all VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
for a in main fix; do
  [ $a = main ] && git checkout -q --detach upstream/main || git checkout -q fix/agc-tests-dma-queue-empty
  cmake -S . -B $B > $O/cm.log 2>&1; nice ninja -C $B $(python3 $S/agc_targets.py $B '^agc_driver_pipelined_dma(_draw_pipeline|_plan_verify)?$' 2>/dev/null) > $O/b.$a.log 2>&1 || { echo BUILD FAIL $a; exit 1; }
  for t in agc_driver_pipelined_dma agc_driver_pipelined_dma_draw_pipeline agc_driver_pipelined_dma_plan_verify; do
    rm -f $O/$a.$t.[0-9]*; seq 150 | xargs -P4 -I{} bash -c "ctest --test-dir $B -R '^$t\$' --timeout 60 -V --output-log $O/$a.$t.{} > /dev/null 2>&1"
    p=$(grep -l '100% tests passed' $O/$a.$t.[0-9]* | wc -l); k=$(grep -l '(Skipped)' $O/$a.$t.[0-9]* | wc -l); echo "$a $t: runs=$(ls $O/$a.$t.[0-9]* | wc -l) ok=$p of-which-skipped=$k VUID=$(cat $O/$a.$t.[0-9]* | grep -c VUID-) loader-lines=$(cat $O/$a.$t.[0-9]* | grep -cE 'VK_LAYER|\[Vulkan Loader\]|lvp')"; cat $O/$a.$t.[0-9]* | grep -oE ': pipelined DMA: .*' | sort | uniq -c
  done
done
echo "FLAKE3 FINISHED $(date -u +%H:%M)"
