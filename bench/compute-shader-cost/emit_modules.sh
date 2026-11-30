#!/bin/bash
# emit_modules.sh LABEL CFG...
# Recompiles each program with LABEL's recompiler and writes work/modules/LABEL_CFG.spv. No GPU work.
set -euo pipefail
source "$(dirname "$0")/common.sh"
label="${1:?usage: emit_modules.sh LABEL CFG...}"; shift
for cfg in "$@"; do
    make_program "$cfg"
    BENCH_SPIRV_ONLY=1 run_harness "$label" "$(program_file "$cfg")" 32 32 "$WORK/modules/${label}_${cfg}.spv" 2>&1 | grep -E "^RESULT|rror" | sed "s/^/$label $cfg /"
done
