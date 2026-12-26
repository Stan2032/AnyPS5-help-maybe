#!/bin/bash
# updates #28866's branch from #21776, then PR 9 from #28866; pushes each only if every check passes
S=/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad; L=/opt/vvl/1.4.363.1/x86_64/share/vulkan/explicit_layer.d
cd /home/user/proto-denorm || exit 1
R='^(agc_shader_memory|agc_shader_disk_cache|agc_driver_waterfall_images|agc_shader_lane_table|agc_driver_image_table|agc_driver_mesh_image_table|agc_driver_read_first_lane|agc_driver_nested|agc_shader_nested|agc_driver_sampler_table|agc_driver_pointer_.*table)|^(agcvsh_packet_writer|aperture_sources|bitfield_mask|ds_condxchg_gds_translation|frame_capture_minimize|frame_capture_minimize_shard_1|frame_capture_minimize_shard_2|guest_agc_driver_debug_unavailable|guest_agc_driver_resources|guest_agc_pm4_nop|guest_indexed_draw|guest_rendering_wait|guest_shader_link|image_by|image_msaa_load|image_pck_n|image_sample_gather|interpolation_reference_range|linear_display_buffer|pixel_ancillary|pm4_header_bounds|ray_tracing_miss|sampler_parameter_bounds|spanned_uniformity|texture_format_lookup|vector_compare_const|vector_compare_i16_u16|vector_constant_factor_tininess|vector_fused_multiply_add|vector_half_double_output_modifiers|vector_mad_denormal_modes|vector_mad_legacy|vector_min_max_med16|wave32_wide_subgroup|shader_[a-z0-9_]*|ir_[a-z_]*|spirv_[a-z_]*|descriptor_layout_limits|scalar_[a-z0-9_]*)$'
export ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 MESA_SHADER_CACHE_DISABLE=true VK_LAYER_PATH=$L VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer
one(){ # branch, ref to merge, base ref for the diff, captures
  B=$1; echo "=== $B"; [ -z "$(git status --short | grep -v '^??')" ] || { echo DIRTY; return 1; }
  if git merge-base --is-ancestor origin/$B $B && git merge-base --is-ancestor $2 $B; then git checkout -q $B || return 1; echo "using the local merge"; else
  git checkout -q -B $B origin/$B || return 1
  git merge --no-edit -q $2 > $S/upd_merge.txt 2>&1 || { echo "MERGE CONFLICT"; git merge --abort; return 1; }; fi
  echo "head $(git rev-parse --short=11 HEAD) includes $2 $(git rev-parse --short=11 $2)"; echo "diff vs it: $(git diff --name-only $2 HEAD | xargs -n1 basename | tr '\n' ' ')"
  git merge-tree --write-tree upstream/main HEAD >/dev/null 2>&1 && echo "main: clean" || { echo "main: CONFLICT"; return 1; }
  git -c protocol.file.allow=always submodule update --init --recursive -q 2>&1 | grep -i fatal | head -2
  cmake -S . -B build > $S/upd_cmake.log 2>&1 || { echo "CMAKE FAIL"; return 1; }
  T=$(python3 $S/agc_targets.py build "$R" 2>/dev/null); [ -n "$T" ] || { echo "NO TARGETS"; return 1; }
  git merge-base --is-ancestor c7f9d8bd135 HEAD && echo "replay: main's own ABI handling" || python3 $S/replay_bda_patch.py > /dev/null || { echo "REPLAY PATCH FAIL"; git checkout -q -- .; return 1; }
  nice ninja -C build $T agc_shader_replay > $S/upd_build.log 2>&1 || { echo "BUILD FAIL"; grep -m3 error: $S/upd_build.log; git checkout -q -- .; return 1; }
  git checkout -q -- core/libs/prx/libSceAgcDriver/tools/ShaderReplay.cpp; echo "programs $(echo $T | wc -w)"
  fail=0
  cap(){ p=$(timeout 900 build/core/libs/prx/libSceAgcDriver/agc_shader_replay --prepare $2 2>&1 | grep -E '^  (prepared|resource analysis)' | head -1 | cut -c1-100); echo "$1 capture: ${p:-EMPTY}"; }
  { cap 28515 $S/req28515/in/shader_217207ec00_failed.req; [ -n "$4" ] && cap WDL $S/reqwdl/in/shader_e001c80100.prepare.req; } > $S/upd_cap.txt &
  for p in 25.2.8:/usr/share/vulkan/icd.d/lvp_icd.json 26.0.8:$S/lvp2608_icd.json; do n=${p%%:*}; o=$S/upd_t_$n.log
    VK_ICD_FILENAMES=${p#*:} ctest --test-dir build -R "$R" -E '^agc_driver_image_table$' -j3 --timeout 300 -V > $o 2>&1
    r=$(grep -E '% tests passed' $o); echo "$n: $r PASSED=$(grep -cE ' Passed ' $o) SKIPPED=$(grep -cE '\*\*\*Skipped' $o) NOTRUN=$(grep -cE '\*\*\*Not Run' $o) VUID=$(grep -c VUID- $o)"; grep -E '\*\*\*(Failed|Exception|Timeout|Not Run)' $o | head -5 | cut -c1-120
    echo "$r" | grep -q ' 0 tests failed' && ! grep -q 'VUID-' $o || fail=1; done
  wait; for p in 25:/usr/share/vulkan/icd.d/lvp_icd.json 26:$S/lvp2608_icd.json; do VK_ICD_FILENAMES=${p#*:} python3 /home/user/claude-context/data/scripts/run_one_untimed.py build agc_driver_image_table $S/upd_it_${p%%:*}.log > $S/upd_it.txt; echo "image_table alone, Mesa ${p%%:*}: $(cat $S/upd_it.txt) VUID=$(grep -c VUID- $S/upd_it_${p%%:*}.log)"; grep -q 'rc=0' $S/upd_it.txt && ! grep -q VUID- $S/upd_it_${p%%:*}.log || fail=1; done
  cat $S/upd_cap.txt; [ "$(grep -c prepared $S/upd_cap.txt)" = "$(wc -l < $S/upd_cap.txt)" ] || fail=1
  F=core/libs/prx/libSceAgcDriver/tests/execution/WaterfallImages.cpp; sed -i 's/subgroupSize < 32u/subgroupSize < 8u/' $F; git diff --quiet -- $F && { echo "GATE NOT LOWERED"; fail=1; }
  nice ninja -C build tests/agc_driver_waterfall_images_tests > /dev/null 2>&1 || { echo "WF BUILD FAIL"; fail=1; }
  wf(){ o=$S/upd_wf_$1_$3_$4.log; APS5_BINDLESS_IMAGES=${3#off} LP_NATIVE_VECTOR_WIDTH=$4 VK_ICD_FILENAMES=$2 ctest --test-dir build -R '^agc_driver_waterfall_images$' -V > $o 2>&1; grep -q 'images \.* *Passed' $o && ! grep -q VUID- $o && echo ok || echo "FAIL $1 $3 $4"; }
  for p in 25:/usr/share/vulkan/icd.d/lvp_icd.json 26:$S/lvp2608_icd.json; do for b in 1 off; do for w in 256 512; do wf ${p%%:*} ${p#*:} $b $w & done; wait; done; done > $S/upd_wf.txt
  echo "waterfall, gate lowered: $(grep -c '^ok' $S/upd_wf.txt) of 8"; grep FAIL $S/upd_wf.txt; [ "$(grep -c '^ok' $S/upd_wf.txt)" = 8 ] || fail=1
  git checkout -q -- $F; c=$(python3 tools/check_conventions.py --base upstream/main 2>&1 | tail -1); echo "conventions: $c"; echo "$c" | grep -q 'All conventions checks passed' || fail=1
  [ -z "$(git status --short | grep -v '^??')" ] || { echo DIRTY-after; fail=1; }
  [ $fail = 0 ] || { echo "NOT PUSHED"; return 1; }
  timeout 900 git push -q origin HEAD:$B 2>&1 | grep -v '^remote' | tail -2; git fetch -q origin; echo "PUSHED $(git rev-parse --short=11 origin/$B)"
}
git fetch -q origin
one topic/shader-lane-table-nested-join origin/topic/shader-lane-table-observed-loads "" wdl
echo done
