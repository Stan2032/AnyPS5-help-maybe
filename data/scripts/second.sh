#!/bin/bash
# second look, 25 Dec: the two held findings on newest main, without and with our test-only fix, 4 Mesas, 3 repeats
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; cd /home/user/proto-denorm || exit 1; B=build-spvt; O=$S/second; mkdir -p $O
RX='^(agc_driver_image_resinfo_dimension|agc_driver_layered_array_color_draw)$'
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
b(){ git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cmake -S . -B $B > $O/cmake.log 2>&1 || { echo "STOP cmake"; exit 1; }; T=$(python3 $S/agc_targets.py $B "$RX" 2>/dev/null); nice ninja -j4 -C $B $T > $O/b_$1.log 2>&1 || { echo "STOP build $1"; grep -m3 error: $O/b_$1.log; exit 1; }; echo "$1 $(git rev-parse --short=11 HEAD)"; }
t(){ for m in 2528:/usr/share/vulkan/icd.d/lvp_icd.json 2608:$S/lvp2608_icd.json 2626:$S/lvp2626_icd.json main:$S/lvp_main_icd.json; do for i in 1 2 3; do L=$O/$1_${m%%:*}_$i.log; VK_ICD_FILENAMES=${m#*:} ctest --test-dir $B -R "$RX" -j2 --timeout 120 -V > $L 2>&1; echo "  $1 ${m%%:*} #$i: $(grep -E '[0-9]+/[0-9]+ Test' $L | sed -E 's/.*: (agc_driver_)?([a-z_]+) \.*\s*(\S+).*/\2=\3/' | sort | tr '\n' ' ') VUID=$(grep -c VUID- $L) layer=$(grep -c "Insert instance layer \"VK_LAYER_KHRONOS_validation" $L)"; done; done; }
git checkout -q --detach upstream/main; b main; t main
git merge -q --no-edit origin/fix/agc-tests-lavapipe-limits || { echo "STOP merge"; exit 1; }; b fix; t fix
echo "SECOND FINISHED $(date -u +%H:%M)"
