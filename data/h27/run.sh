#!/bin/bash
# after M27: does d8c6a0e934d (header check once per invocation) change the driver-inlined size, RADV create time and peak memory? parent against commit
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; O=$S/h27; cd /home/user/proto-denorm || exit 1
until grep -aqE 'M27 FINISHED|^STOP' $S/m27/out.txt; do sleep 5; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || { echo "STOP dirty"; exit 1; }
export REPO=$PWD BUILD=$PWD/build WORK=$S/hdr/work JOBS=4; T=$S/hdr/tools; D=core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp
for v in hpar:d8c6a0e934d^ hcom:d8c6a0e934d; do l=${v%%:*}; git checkout -q --detach ${v#*:} && git -c protocol.file.allow=always submodule update --init --recursive -q 2>/dev/null; cp $T/ComputeCostHarness.cpp $D; cmake -S . -B build > $O/cm_$l.log 2>&1; $T/build_harness.sh $l > $O/b_$l.log 2>&1 || { echo "STOP build $l"; grep -m3 error $O/b_$l.log; rm -f $D; exit 1; }; echo "built $l $(git rev-parse --short=11 HEAD) $(date -u +%H:%M)"; rm -f $D; done
C="4_8_2 4_8_1 8_8_1 16_8_1"; for l in hpar hcom; do $T/emit_modules.sh $l $C 2>&1 | grep -oE '^.*spirv_words=[0-9]+'; done
sz() { r=$($T/inlined_size.sh $1 2>$O/sz.err); echo "${r:-overflow/$(grep -ac 'ID overflow' $O/sz.err)}"; }
for c in $C; do echo "size $c parent $(sz $WORK/modules/hpar_$c.spv) commit $(sz $WORK/modules/hcom_$c.spv)"; done
for r in 1 2 3; do for c in 8_8_1 16_8_1; do for l in hpar hcom; do echo "radv $c $l #$r $( { env LD_LIBRARY_PATH=$S/libdrm_prefix/lib/x86_64-linux-gnu AMDGPU_GPU_ID=navi21 LD_PRELOAD=$S/mesa_main/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so VK_ICD_FILENAMES=$S/mesa_main/radv_icd.json MESA_SHADER_CACHE_DISABLE=true timeout 600 $S/bench_work/pipeline_cost $WORK/modules/${l}_$c.spv; } 2>&1 | grep -oE 'create_ms=[0-9.]+|rss_peak_mib=[0-9.]+|failed.*|rror.*' | tr '\n' ' ')"; done; done; done
[ -z "$(git status --short --ignore-submodules | grep -v '^??')" ] || echo "DIRTY after"; echo "H27 FINISHED $(date -u +%H:%M)"
