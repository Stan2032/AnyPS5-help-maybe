#!/bin/bash
# check_hashes.sh LABEL_A LABEL_B CFG...
# Runs each program once per label on lavapipe and prints hashes of the output buffer and of the guest block the
# callees store into. Address randomization is off, because the block holds a buffer descriptor with a host pointer.
set -uo pipefail
source "$(dirname "$0")/common.sh"
a="${1:?usage: check_hashes.sh LABEL_A LABEL_B CFG...}"; b="${2:?}"; shift 2
for cfg in "$@"; do
    make_program "$cfg"
    for label in "$a" "$b"; do
        line=$(LD_LIBRARY_PATH="$WORK/$label" ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 \
            setarch "$(uname -m)" -R "$(harness "$label")" "$(program_file "$cfg")" 32 32 2>&1 | grep -E '^CHECK' | head -1)
        echo "cfg=$cfg label=$label $line"
    done
done
