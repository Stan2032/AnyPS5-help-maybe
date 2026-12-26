#!/bin/bash
# one bisect step: 0 = within budget, 1 = the 44-of-42 failure, 125 = cannot tell
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/alloc; cd /home/user/proto-denorm || exit 128; B=build-spvt; t=agc_driver_draw_allocations; h=$(git rev-parse --short=11 HEAD)
export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_ICD_FILENAMES=$S/lvp2608_icd.json
git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
cmake -S . -B $B > $O/cmake.log 2>&1 || { echo "$h CMAKE FAIL"; exit 125; }
T=$(python3 $S/agc_targets.py $B "^$t\$" 2>/dev/null); nice ninja -j4 -C $B $T > $O/b.log 2>&1 || { echo "$h BUILD FAIL $(grep -m1 ' error: ' $O/b.log | cut -c1-160)"; exit 125; }
r=""; for i in 1 2 3; do ctest --test-dir $B -R "^$t\$" --timeout 300 --output-on-failure -V > $O/$h.$i.log 2>&1 && r="$r ok" || r="$r FAIL"; done
echo "$h:$r | $(grep -hoE '\[[a-z ]+\]: [0-9]+ allocations made on every draw' $O/$h.1.log | tail -3 | tr '\n' ';') $(grep -hE 'more than the' $O/$h.1.log | head -1 | cut -c1-190) ($(git log -1 --format='%s' | cut -c1-70)) $(date -u +%H:%M)"
case "$r" in " ok ok ok") exit 0;; *"FAIL FAIL FAIL") exit 1;; *) exit 125;; esac
