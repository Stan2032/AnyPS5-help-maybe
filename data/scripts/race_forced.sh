#!/bin/bash
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/race4; cd /home/user/proto-denorm || exit 1; F=core/libs/prx/libSceAgcDriver/tests/execution; R=fix/agc-tests-idle-store-race
export ANYPS5_REQUIRE_VULKAN=1 MESA_SHADER_CACHE_DISABLE=true ANYPS5_NO_SHADER_CACHE=1 GALLIUM_OVERRIDE_CPU_CAPS=avx
one(){ # label, env, test, icd, runs
 local p=0 f=0 k=0 m=""; for i in $(seq $5); do env $2 VK_ICD_FILENAMES=$S/$4_icd.json timeout 100 $O/bin_$1/$(basename $3) > $O/l_$1_$2_$(basename $3)_$4.log 2>&1; r=$?; case $r in 0) p=$((p+1));; 77) k=$((k+1));; *) f=$((f+1)); m=$(grep -E ':' $O/l_$1_$2_$(basename $3)_$4.log | grep -vE '^\[' | tail -1 | cut -c1-90);; esac; done; echo "$1 $2 $(basename $3) $4: pass=$p skip=$k fail=$f $m"; }
b(){ nice ninja -j4 -C build $(cat $O/targets) > $O/b_$1.log 2>&1 || { echo "STOP build $1"; grep -m3 error: $O/b_$1.log; exit 1; }; rm -rf $O/bin_$1; mkdir $O/bin_$1; for t in $(cat $O/targets); do cp build/$t $O/bin_$1/; done; }
b pause; for e in RACE=on APS5_NO_IDLE_STORE=1; do for t in $(cat $O/targets); do one pause $e $t lvp2608 5 & done; wait; done
git checkout -q -- core && git checkout -q -B $R origin/$R && git merge -q --no-edit upstream/main > $O/m.log 2>&1 || { echo "STOP merge"; exit 1; }
git log -1 --format=%B | grep -q Claude-Session || git commit -q --amend -m "Merge upstream main into $R

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0125gxvaRgLMwjs53eqvUzya"
git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; b fix; for i in lvp2608 lvp2626; do for t in $(cat $O/targets); do one fix RACE=on $t $i 10 & done; wait; done
python3 tools/check_conventions.py --base upstream/main > $O/conv.txt 2>&1 && echo "conventions pass" || tail -3 $O/conv.txt
echo "head $(git rev-parse --short=11 HEAD) on main $(git rev-parse --short=11 upstream/main)"; git diff --stat upstream/main HEAD -- . ':!3rdparty' | tail -4; echo "RACE4 FINISHED $(date -u +%H:%M)"
