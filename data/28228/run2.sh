#!/bin/bash
# what drivers receive with and without #28228: freeze + SpecializeSpirv, then RADV navi21 compile-only
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/c28228
until grep -q '^done$' $S/c28228/out.txt; do sleep 10; done
cd $S/asan || exit 1
for v in words=local/words_pr9 decode=local/decode_pr9; do l=${v%%=*}; r=${v#*=}
  git reset -q --hard; git checkout -q --detach $r || exit 1
  python3 $S/replay_bda_patch.py && python3 $O/hook.py || { echo "$l PATCH FAIL"; exit 1; }
  cmake -S . -B build > $O/cmake_$l.log 2>&1 || { echo "$l CMAKE FAIL"; exit 1; }
  nice ninja -C build agc_shader_replay > $O/build_$l.log 2>&1 || { echo "$l BUILD FAIL $(grep -m2 error: $O/build_$l.log)"; exit 1; }
  cp $(find build -type f -name agc_shader_replay | head -1) $O/replay_$l
done
git reset -q --hard
for l in words decode; do for q in $S/req28515/in/shader_217207ec00_failed.req $S/reqwdl/in/shader_e001c80100.prepare.req; do
  n=$(basename $q | cut -c1-17); mkdir -p $O/$l/$n; cp $q $O/$l/$n/c.req
  for f in prep frozen; do ( cd $O/$l/$n && env ANYPS5_NO_SHADER_CACHE=1 $([ $f = frozen ] && echo REPLAY_FREEZE=1) timeout 1500 $O/replay_$l --prepare --spv c.req > $f.log 2>&1; ls -t *.spv | head -1 | xargs -I{} mv {} $f.spv_ ; echo "$l $n $f: $(grep -E 'SPIR-V words' $f.log | tail -1)" ); done
done; done
echo done
