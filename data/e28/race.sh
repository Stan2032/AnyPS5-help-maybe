#!/bin/bash
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/e28; cd /home/user/proto-denorm || exit 1; B=build-spvt; M=$(cat $O/main)
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_LAYER_PATH=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d VK_LOADER_DEBUG=layer VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation
R='^agc_driver_(storage_file_write|copy_surface_bytes|copy_surface_bytes_no_alias|store_pending_identity)$'; D=core/libs/prx/libSceAgcDriver/tests/execution
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo STOP dirty; exit 1; }
b() { cmake -S . -B $B > $O/cm.log 2>&1 || { echo CMAKE FAIL; exit 1; }; nice ninja -j4 -C $B $(python3 $S/agc_targets.py $B "$R" 2>/dev/null) > $O/b.log 2>&1 || { echo "BUILD FAIL $(grep -m1 ' error: ' $O/b.log | cut -c1-200)"; exit 1; }; }
t() { for p in $S/lvp2608_icd.json $S/lvp2626_icd.json; do n=$(basename $p .json); r=""; : > $O/$1.$n.log; for i in $(seq $2); do VK_ICD_FILENAMES=$p ctest --test-dir $B -R "$R" -j3 --timeout 100 --output-on-failure -V > $O/one.log 2>&1; cat $O/one.log >> $O/$1.$n.log; done; for x in storage_file_write copy_surface_bytes copy_surface_bytes_no_alias store_pending_identity; do r="$r $x $(grep -cE "agc_driver_$x .* Passed " $O/$1.$n.log)/$2"; done; echo "  $1 $n:$r VUID=$(grep -c VUID- $O/$1.$n.log) layer=$(grep -c "Insert instance layer .VK_LAYER_KHRONOS_validation" $O/$1.$n.log) missing=$(grep -c "was not found but was requested" $O/$1.$n.log)"; done; grep -hoE 'left no pending image|[a-z ]*pending image[a-z ]*' $O/$1.*.log | sort | uniq -c | sort -rn | head -3; }
pause() { python3 /home/user/claude-context/data/scripts/race_pause.py > $O/pause.txt; keep=$(git diff --name-only | grep -E 'StorageFileWrite|CopySurfaceBytes|StoreOverUntracked' ); for f in $(git diff --name-only -- core); do echo "$keep" | grep -qx "$f" || git checkout -q -- $f; done; echo "paused: $(git diff --name-only -- core | xargs -n1 basename | tr '\n' ' ')"; }
git checkout -q --detach $M; git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
b; t main-normal 10; pause; b; t main-paused 5; git checkout -q -- core
git merge -q --no-edit origin/fix/agc-tests-idle-store-race > /dev/null 2>&1 || { echo MERGE FAIL; exit 1; }
b; t fix-normal 10; pause; b; t fix-paused 5; git checkout -q -- core
echo "RACE FINISHED $(date -u +%H:%M)"
