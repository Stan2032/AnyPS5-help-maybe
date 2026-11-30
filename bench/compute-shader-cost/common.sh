#!/bin/bash
# Shared paths. Override any of them in the environment.
BENCH_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="${REPO:-$(git -C "$BENCH_DIR" rev-parse --show-toplevel)}"
BUILD="${BUILD:-$REPO/build}"
WORK="${WORK:-$BENCH_DIR/work}"
mkdir -p "$WORK/programs" "$WORK/modules" "$WORK/results"

# A program configuration is N_K_S: N callees, K global loads per callee, a store after every S-th load.
program_file() { echo "$WORK/programs/c_$1.bin"; }

make_program() {
    local cfg="$1" n k s
    IFS=_ read -r n k s <<<"$cfg"
    local out; out="$(program_file "$cfg")"
    [ -f "$out" ] || python3 -I "$BENCH_DIR/gen_callees.py" "$n" "$k" "$s" 32 "$out"
}

harness() { echo "$WORK/$1/harness"; }

run_harness() {
    local label="$1"; shift
    LD_LIBRARY_PATH="$WORK/$label" ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 "$(harness "$label")" "$@"
}
