#!/bin/bash
# radv_compare.sh GPU LABEL_A LABEL_B CFG...
# Builds the pipeline of work/modules/LABEL_CFG.spv with RADV through the drm-shim, one process per module, for each
# label, and appends create_ms and peak RSS to work/results/radv.csv. GPU is a drm-shim device name: navi10 (RDNA1),
# navi21 (RDNA2), navi31 (RDNA3), gfx1201 (RDNA4), and others listed in Mesa's src/amd/drm-shim/amdgpu_devices.c.
# Run emit_modules.sh for both labels first. Set SHIM if the shim is not at the path build_drm_shim.sh prints.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
source "$here/../common.sh"
gpu="${1:?usage: radv_compare.sh GPU LABEL_A LABEL_B CFG...}"; a="${2:?}"; b="${3:?}"; shift 3
shim="${SHIM:-$WORK/mesa/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so}"
icd="${RADV_ICD:-/usr/share/vulkan/icd.d/radeon_icd.json}"
[ -f "$shim" ] || { echo "no drm-shim at $shim; run radv/build_drm_shim.sh"; exit 1; }
[ -x "$WORK/pipeline_cost" ] || "$here/build_pipeline_cost.sh" > /dev/null
out="$WORK/results/radv.csv"
for cfg in "$@"; do
    for label in "$a" "$b"; do
        module="$WORK/modules/${label}_${cfg}.spv"
        [ -f "$module" ] || { echo "missing $module; run emit_modules.sh $label $cfg"; continue; }
        log="$WORK/results/radv_run.log"
        watch=$(AMDGPU_GPU_ID="$gpu" LD_PRELOAD="$shim" VK_ICD_FILENAMES="$icd" MESA_SHADER_CACHE_DISABLE=true \
            "$BENCH_DIR/watch.sh" "${LIMIT:-1800}" "$log" "$WORK/pipeline_cost" "$module" ${PIPELINE_ARGS:-} | tr '\n' ' ')
        line=$(grep -E '^PIPELINE|failed|rror' "$log" | tail -1 | sed -E 's/.*(create_ms=[0-9.]+).*(rss_peak_mib=[0-9.]+)/\1 \2/')
        echo "gpu=$gpu cfg=$cfg label=$label $line $watch" | tee -a "$out"
    done
done
