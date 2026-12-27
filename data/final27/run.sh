#!/bin/bash
# all three PRs together on the newest main; layer on; three Mesas at once; CPU limit (avx) and native
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/final; cd /home/user/proto-denorm || exit 1; B=build-spvt
until grep -qE 'FLAKE FINISHED|FAIL|DIRTY' $S/flake/out.txt; do sleep 3; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
M=$(git rev-parse upstream/main); git checkout -q --detach $M; for b in topic/agc-draw-snapshot-epoch-zero fix/agc-tests-idle-store-race fix/agc-flat-lds-bounds-run-on-lavapipe; do git merge -q --no-edit origin/$b > /dev/null 2>&1 || { echo "MERGE FAIL $b"; exit 1; }; done
git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
R='^agc_(driver_recorder|draw_snapshot.*|draw_input.*|owned_.*|draw_inputs_.*|untracked_forget|idle_publish_wait|recorder_.*|driver_(storage_file_write|copy_surface_bytes|copy_surface_bytes_no_alias|store_pending_identity)|driver_flat_aperture.*)$'
cmake -S . -B $B > $O/cm.log 2>&1 || { echo CMAKE FAIL; exit 1; }; nice ninja -C $B $(python3 $S/agc_targets.py $B "$R" 2>/dev/null) > $O/b.log 2>&1 || { echo BUILD FAIL; grep -m2 error: $O/b.log; exit 1; }
echo "main $(git rev-parse --short=11 $M) + 3 PRs built $(date -u +%H:%M); differs from main: $(git diff --name-only $M HEAD | xargs -n1 basename | tr '\n' ' ')"
export MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
t(){ L=$O/$2.$3.log; [ $3 = avx ] && export GALLIUM_OVERRIDE_CPU_CAPS=avx; VK_ICD_FILENAMES=$1 ctest --test-dir $B -R "$R" -j1 --timeout 300 --output-on-failure --output-log $L -V > /dev/null 2>&1; echo "  $2 $3: pass=$(grep -cE 'Test +#.* Passed ' $L) skip: $(grep -E 'Test +#.*\*\*\*Skipped' $L | grep -oE 'agc_[a-z0-9_]+' | sort | tr '\n' ' ')VUID=$(grep -c VUID- $L) fail: $(grep -E 'Test +#.*\*\*\*(Failed|Timeout|Exception|Not Run)' $L | grep -oE 'agc_[a-z0-9_]+' | sort -u | tr '\n' ' ')"; }
for c in avx native; do for p in /usr/share/vulkan/icd.d/lvp_icd.json:25.2.8 $S/lvp2608_icd.json:26.0.8 $S/lvp2626_icd.json:26.2.6; do t ${p%%:*} ${p##*:} $c & done; wait; done
git checkout -q --detach $M; echo "FINAL FINISHED $(date -u +%H:%M)"
