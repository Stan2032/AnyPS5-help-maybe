#!/bin/bash
# full ^agc_ sweep of local/combined (main 2c78026 + all our branches) on 26.0.8 and 26.2.6; failures re-run alone x3 and compared with this morning's lists
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/sweep24b; mkdir -p $O; cd /home/user/proto-denorm || exit 1
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo DIRTY; exit 1; }
git checkout -q --detach local/combined || exit 1; echo "tree $(git rev-parse --short=11 HEAD)"
git -c protocol.file.allow=always submodule update --init --recursive -q || { echo SUBMODULE FAIL; exit 1; }
cmake -S . -B build > $O/cmake.log 2>&1 || { echo CMAKE FAIL; exit 1; }
T=$(grep -rhE '^add_test\(\[=\[agc_' build --include=CTestTestfile.cmake | grep -oE '"/home/user/proto-denorm/build/[^"]+"' | tr -d '"' | sed 's|^/home/user/proto-denorm/build/||' | sort -u > $O/paths.txt; ninja -C build -t targets all 2>/dev/null | cut -d: -f1 | sort -u > $O/all.txt; comm -12 $O/paths.txt $O/all.txt | tr '\n' ' ')
echo "targets $(echo $T | wc -w) (morning list $(wc -w < $S/sweep24/build_targets.txt))"
nice ninja -j4 -C build $T $(comm -12 <(tr ' ' '\n' < $S/sweep24/build_targets.txt | sort -u) $O/all.txt | tr '\n' ' ') > $O/build.log 2>&1 || { echo BUILD FAIL; grep -E -A3 '^FAILED| error:' $O/build.log | head -12; exit 1; }
echo "built $(date -u +%H:%M)"; export GALLIUM_OVERRIDE_CPU_CAPS=avx MESA_SHADER_CACHE_DISABLE=true ANYPS5_REQUIRE_VULKAN=1
for icd in $S/lvp2608_icd.json $S/lvp2626_icd.json; do n=$(basename $icd .json); export VK_ICD_FILENAMES=$icd
  ctest --test-dir build -R '^agc_' -j6 --timeout 600 > $O/$n.log 2>&1
  echo "$n $(date -u +%H:%M): passed=$(grep -cE 'Test +#[0-9]+:.* Passed ' $O/$n.log) skipped=$(grep -c '\*\*\*Skipped' $O/$n.log) notrun=$(grep -c '\*\*\*Not Run' $O/$n.log) $(grep -E 'tests passed' $O/$n.log)"
  grep -E '^\s+[0-9]+ - ' $O/$n.log | sed -E 's/^\s+[0-9]+ - //' > $O/$n.list; grep -v '(Skipped)' $O/$n.list > $O/$n.failed
  while read -r line; do t=${line%% *}; r=""; for i in 1 2 3; do ctest --test-dir build -R "^$t\$" --timeout 600 > $O/solo_${n}_$t.log 2>&1 && r="${r}P" || r="${r}F"; done; grep -q "^$t " $S/sweep24/$n.failed && was=known || was=NEW; echo "  $line | alone x3: $r | $was"; done < $O/$n.failed
  echo "  newly skipped: $(comm -13 <(grep '(Skipped)' $S/sweep24/$n.list | cut -d' ' -f1 | sort) <(grep '(Skipped)' $O/$n.list | cut -d' ' -f1 | sort) | tr '\n' ' ')"
done; echo done
