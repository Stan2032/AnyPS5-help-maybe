#!/bin/bash
# full ^agc_ lavapipe sweep of main + every waiting branch; usage: sweep24.sh
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/sweep24; mkdir -p $O
cd /home/user/proto-denorm || exit 1
if [ "$1" != test ]; then
[ -z "$(git status --short | grep -v '^??')" ] || { echo DIRTY; exit 1; }
T=$(cat $O/tree 2>/dev/null); if [ -n "$T" ]; then git checkout -q --detach $T; else git checkout -q --detach upstream/main; fi
for r in $(git rev-parse topic/shader-lane-table-nested-join) origin/topic/shader-bda-store-one-lookup-on-main origin/fix/agc-depth-convert-sticky-bit origin/topic/shader-table-store-shared-texel origin/fix/agc-flat-lds-bounds-run-on-lavapipe origin/topic/agc-draw-snapshot-epoch-zero; do
  git merge -q --no-edit $r > $O/merge.log 2>&1 && echo "merged $r" || { echo "CONFLICT $r: $(git diff --name-only --diff-filter=U | tr '\n' ' ')"; git merge --abort; }
done
git -c protocol.file.allow=always submodule update --init --recursive -q || { echo SUBMODULE FAIL; exit 1; }
echo "tree $(git rev-parse --short=11 HEAD) on main $(git rev-parse --short=11 upstream/main)"
cmake -S . -B build > $O/cmake.log 2>&1 || { echo CMAKE FAIL; tail -3 $O/cmake.log; exit 1; }
nice ninja -j4 -C build $(tr "\n" " " < $O/build_targets.txt) > $O/build.log 2>&1 || { echo BUILD FAIL; grep -E -A3 '^FAILED|CMake Error| error:' $O/build.log | head -12; exit 1; }
echo "built $(date -u +%H:%M)"
[ "$1" = build ] && { echo done; exit 0; }
fi
for icd in $S/lvp2608_icd.json $S/lvp2626_icd.json; do n=$(basename $icd .json)
  GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true VK_ICD_FILENAMES=$icd ANYPS5_REQUIRE_VULKAN=1 ctest --test-dir build -R '^agc_' -j6 --timeout 600 > $O/$n.log 2>&1
  p=$(grep -cE 'Test +#[0-9]+:.* Passed ' $O/$n.log); k=$(grep -c '\*\*\*Skipped' $O/$n.log)
  echo "$n $(date -u +%H:%M): passed=$p skipped=$k $(grep -E 'tests passed' $O/$n.log)"
  grep -E '^\s+[0-9]+ - ' $O/$n.log | sed -E 's/^\s+[0-9]+ - //' > $O/$n.list
  grep -v '(Skipped)' $O/$n.list > $O/$n.failed
  while read -r line; do t=$(echo "$line" | cut -d' ' -f1); r=""; for i in 1 2 3; do GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true VK_ICD_FILENAMES=$icd ANYPS5_REQUIRE_VULKAN=1 ctest --test-dir build -R "^$t\$" --timeout 600 > $O/solo_$t.log 2>&1 && r="${r}P" || r="${r}F"; done
    grep -q "^$t " $S/sweep23/$n.failed && was=known || was=NEW; echo "  $line | alone x3: $r | $was"; done < $O/$n.failed
  echo "  newly skipped: $(comm -13 <(grep '(Skipped)' $S/sweep23/$n.list | cut -d' ' -f1 | sort) <(grep '(Skipped)' $O/$n.list | cut -d' ' -f1 | sort) | tr '\n' ' ')"
done
echo done
