#!/bin/bash
# lavapipe_ab.sh LABEL_A LABEL_B CFG...
# Times recompile, pipeline creation (NIR) and the first dispatch (lavapipe compiles LLVM there) for each program,
# alternating A, B, B, A. Mesa's shader cache is off so every run compiles cold. Results go to work/results/lavapipe_ab.csv.
set -uo pipefail
source "$(dirname "$0")/common.sh"
a="${1:?usage: lavapipe_ab.sh LABEL_A LABEL_B CFG...}"; b="${2:?}"; shift 2
out="$WORK/results/lavapipe_ab.csv"
for cfg in "$@"; do
    make_program "$cfg"
    for label in "$a" "$b" "$b" "$a"; do
        log="$WORK/results/run.log"
        watch=$(MESA_SHADER_CACHE_DISABLE=true LD_LIBRARY_PATH="$WORK/$label" ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 \
            "$BENCH_DIR/watch.sh" "${LIMIT:-1800}" "$log" "$(harness "$label")" "$(program_file "$cfg")" 32 32 | tr '\n' ' ')
        line=$(grep -E '^RESULT|rror|terminate' "$log" | tail -1)
        echo "cfg=$cfg label=$label $line $watch" | tee -a "$out"
    done
done
