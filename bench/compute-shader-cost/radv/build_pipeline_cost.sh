#!/bin/bash
# build_pipeline_cost.sh: compiles pipeline_cost against the repository's Vulkan headers into work/pipeline_cost.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
source "$here/../common.sh"
c++ -O2 -std=c++17 -I "$REPO/3rdparty/Vulkan-Headers/include" "$here/pipeline_cost.cpp" -o "$WORK/pipeline_cost" -l:libvulkan.so.1
echo "$WORK/pipeline_cost"
