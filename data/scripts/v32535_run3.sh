#!/bin/bash
# #32535: bda_device to the end, driver cache off and on, plus per-pipeline time
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/v32535; cd /home/user/proto-denorm || exit 1; B=build-spvt
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
git checkout -q local/v32535 && git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/c3.log 2>&1; nice ninja -j4 -C $B $(python3 $S/agc_targets.py $B '^agc_driver_bda_device$' 2>/dev/null) > $O/b3.log 2>&1 || { echo "STOP build"; exit 1; }
export GALLIUM_OVERRIDE_CPU_CAPS=avx ANYPS5_REQUIRE_VULKAN=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json
echo "cache off: $(MESA_SHADER_CACHE_DISABLE=true timeout 1500 python3 $S/itime/one.py $B agc_driver_bda_device $O/r3_off.log || echo TIMEOUT)"; grep -vE 'VulkanDevice\]' $O/r3_off.log | tail -2 | cut -c1-200; echo "batches over 15 s: $(grep -c 'after 15 s' $O/r3_off.log)"
rm -rf $O/mcache; mkdir $O/mcache
for i in 1 2; do echo "fresh cache dir, run $i: $(MESA_SHADER_CACHE_DIR=$O/mcache timeout 1500 python3 $S/itime/one.py $B agc_driver_bda_device $O/r3_on$i.log || echo TIMEOUT)"; grep -vE 'VulkanDevice\]' $O/r3_on$i.log | tail -1 | cut -c1-160; done
pkill -f 'tests/agc_driver_bda_device_tests'; echo "RUN3 FINISHED $(date -u +%H:%M)"
