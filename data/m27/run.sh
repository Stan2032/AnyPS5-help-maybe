#!/bin/bash
# after the c10 sweep: PR 5 against main a3c2f25: driver-inlined size, output hashes, RADV create time and peak memory (3 alternating rounds)
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/m27; cd /home/user/proto-denorm || exit 1; M=a3c2f257a44
until grep -qE 'C10 FINISHED|STOP' $S/c10/out.txt; do sleep 10; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
export REPO=$PWD BUILD=$PWD/build WORK=$S/hdr/work JOBS=4; T=$S/hdr/tools; D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp
git checkout -q -B local/pr5main $M && git merge -q --no-edit origin/topic/shader-bda-store-one-lookup-on-main >/dev/null 2>&1 || { echo "STOP merge"; exit 1; }
for v in d27m:$M d27p:local/pr5main; do l=${v%%:*}; git checkout -q ${v#*:} && git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > $O/cm_$l.log 2>&1; $T/build_harness.sh $l > $O/b_$l.log 2>&1 || { echo "STOP build $l"; grep -m3 error $O/b_$l.log; rm -f $D; exit 1; }; echo "built $l $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"; rm -f $D; done
C="4_8_2 4_8_1 8_8_1 16_8_1"; for l in d27m d27p; do $T/emit_modules.sh $l $C 2>&1 | grep -oE '^.*spirv_words=[0-9]+'; done
for c in $C; do echo "size $c main $($T/inlined_size.sh $WORK/modules/d27m_$c.spv) pr5 $($T/inlined_size.sh $WORK/modules/d27p_$c.spv)"; done
$T/check_hashes.sh d27m d27p 1_8_1 2_8_1 4_8_2 2>&1 | cut -c1-120
for r in 1 2 3; do for c in 8_8_1 16_8_1; do for l in d27m d27p; do echo "radv $c $l #$r $( { env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 600 $S/bench_work/pipeline_cost $WORK/modules/${l}_$c.spv; } 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ')"; done; done; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || echo "DIRTY after"; git checkout -q --detach $M; echo "M27 FINISHED $(date -u +%H:%M)"
