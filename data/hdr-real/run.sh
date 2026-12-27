#!/bin/bash
# slowdown fix and PR 5 on the two real captures: base = PR 9 (needed to compile both). Specialised module, BDA calls, RADV navi21 compile (user CPU, peak memory), alternating rounds
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/hreal; cd /home/user/proto-denorm || exit 1; P9=origin/topic/shader-lane-table-nested-join
H=origin/fix/shader-bda-header-check-once; P5=origin/topic/shader-bda-store-one-lookup-on-main
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
for v in base "hdr $H" "p5 $P5" "both $H $P5"; do set -- $v; l=$1; shift
  git checkout -q -f --detach $P9; for b in "$@"; do git merge -q --no-edit $b >/dev/null 2>&1 || { echo "STOP merge $l"; git merge --abort; exit 1; }; done
  git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null
  python3 $S/replay_bda_patch.py > $O/patch_$l.log 2>&1 && python3 $O/hook.py >> $O/patch_$l.log 2>&1 || { echo "STOP patch $l"; tail -2 $O/patch_$l.log; git checkout -q -- .; exit 1; }
  cmake -S . -B build > $O/cm_$l.log 2>&1; nice ninja -C build agc_shader_replay > $O/b_$l.log 2>&1 || { echo "STOP build $l"; grep -m2 error: $O/b_$l.log; git checkout -q -- .; exit 1; }
  cp $(find build -type f -name agc_shader_replay | head -1) $O/replay_$l; git checkout -q -- .; echo "built $l $(date -u +%H:%M)"
done
one(){ l=$1; q=$2; n=$(basename $q | cut -c1-17); mkdir -p $O/$l/$n; cp $q $O/$l/$n/c.req; cd $O/$l/$n; rm -f *.spv *.spv_; ANYPS5_NO_SHADER_CACHE=1 REPLAY_FREEZE=1 timeout 1500 $O/replay_$l --prepare --spv c.req > frozen.log 2>&1; mv $(ls -t *.spv | head -1) frozen.spv_ 2>/dev/null
  spirv-dis --raw-id frozen.spv_ > f.dis 2>/dev/null || spirv-dis frozen.spv_ > f.dis; echo "$l $n words=$(( $(stat -c%s frozen.spv_)/4 )) $(python3 - f.dis <<'PY'
import re,sys,collections
t=open(sys.argv[1]).read(); names=dict(re.findall(r'OpName (%\w+) "([^"]+)"',t)); c=collections.Counter(names.get(x,x) for x in re.findall(r'OpFunctionCall %\w+ (%\w+)',t))
print('calls:',' '.join(f'{k}={v}' for k,v in c.most_common() if 'bda' in k)[:400])
PY
)"; rm -f f.dis; }
export -f one; export O
for l in base hdr p5 both; do for q in $S/req28515/in/shader_217207ec00_failed.req $S/reqwdl/in/shader_e001c80100.prepare.req; do echo "$l $q"; done; done | xargs -P3 -L1 bash -c 'one $0 $1' | sort
echo "MODULES DONE $(date -u +%H:%M)"
rv(){ ( ulimit -c 0; env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so timeout 600 $S/bench_work/pipeline_cost $O/$1/$2/frozen.spv_ 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ' ); }
for r in 1 2 3 4 5; do for n in shader_217207ec00 shader_e001c80100; do o="base hdr p5 both"; [ $((r%2)) = 0 ] && o="both p5 hdr base"; for l in $o; do echo "radv $n $l #$r $(rv $l $n)"; done; done; done
git checkout -q --detach upstream/main; echo "HREAL FINISHED $(date -u +%H:%M)"
