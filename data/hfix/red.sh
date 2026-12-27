#!/bin/bash
# after the lane update: the new contract alone on main must fail, with the fix it must pass; conventions
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/hfix; cd /home/user/proto-denorm || exit 1; M=4ccdec672f0
until grep -qE 'LANE4 FINISHED|FETCH FAILED' $S/upd4.out; do sleep 5; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
git checkout -q -B local/hfix-red $M && git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; python3 $O/test.py || { echo "STOP test.py"; exit 1; }; git commit -qam "local: contract only"
export ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_ICD_FILENAMES=$S/lvp2608_icd.json
N=$(grep -rlE 'BdaContracts.cpp' core/libs/prx/libSceAgcDriver --include=*.cmake --include=CMakeLists.txt | xargs grep -hE 'BdaContracts.cpp' | head -3 | cut -c1-200); echo "in: $N"
go() { cmake -S . -B build > $O/red_cm.log 2>&1; nice ninja -j4 -C build $(python3 $S/agc_targets.py build '^agc_driver_bda_device$' 2>/dev/null) > $O/red_b_$1.log 2>&1 || { echo "STOP build $1"; grep -m3 error: $O/red_b_$1.log | cut -c1-250; exit 1; }; ctest --test-dir build -R '^agc_driver_bda_device$' -V > $O/red_$1.log 2>&1; echo "$1: $(grep -E 'Test +#' $O/red_$1.log | cut -c1-90) | $(grep -oE 'a function called by the BDA lookups.*' $O/red_$1.log | head -1 | cut -c1-120)"; }
go contract_only; python3 $O/apply.py && git commit -qam "local: fix" && go with_fix
python3 tools/check_conventions.py --base $M 2>&1 | tail -4
git diff --stat $M | cat; git checkout -q --detach $M; echo "RED FINISHED $(date -u +%H:%M)"
