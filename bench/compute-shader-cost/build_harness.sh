#!/bin/bash
# build_harness.sh LABEL
# Builds the harness against the current checkout and copies it, with the libSceAgcDriver.prx it loads,
# into work/LABEL. Build one label per revision you want to compare (for example main and a branch).
set -euo pipefail
source "$(dirname "$0")/common.sh"
label="${1:?usage: build_harness.sh LABEL}"
dest="$REPO/core/libs/prx/libSceAgcDriver/tests/execution/ComputeCostHarness.cpp"
cp "$BENCH_DIR/ComputeCostHarness.cpp" "$dest"
trap 'rm -f "$dest"' EXIT
cmake --build "$BUILD" --target agc_driver_compute_cost_harness_tests -j"${JOBS:-$(nproc)}"
mkdir -p "$WORK/$label"
cp "$BUILD/tests/agc_driver_compute_cost_harness_tests" "$WORK/$label/harness"
for prx in libSceAgcDriver.prx libc.prx libkernel.prx; do
    cp "$BUILD/core/libs/libs/unpatched/$prx" "$WORK/$label/"
done
git -C "$REPO" log --oneline -1 > "$WORK/$label/revision.txt"
echo "built $label at $(cat "$WORK/$label/revision.txt")"
