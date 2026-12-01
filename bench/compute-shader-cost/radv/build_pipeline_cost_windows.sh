#!/bin/bash
# build_pipeline_cost_windows.sh: cross-compiles pipeline_cost as work/pipeline_cost.exe with MinGW-w64
# (apt install g++-mingw-w64-x86-64-posix). It links vulkan-1.dll, which every Windows GPU driver installs, through an
# import library made here, so no Vulkan SDK is needed. See nvidia/README.md for running it on a Windows PC.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
source "$here/../common.sh"
tmp="$(mktemp -d)"; trap 'rm -r "$tmp"' EXIT
{ echo "LIBRARY vulkan-1.dll"; echo "EXPORTS"
  grep -o '\bvk[A-Z][A-Za-z0-9]*(' "$here/pipeline_cost.cpp" | tr -d '(' | sort -u; } > "$tmp/vulkan-1.def"
x86_64-w64-mingw32-dlltool -d "$tmp/vulkan-1.def" -l "$tmp/libvulkan-1.a"
x86_64-w64-mingw32-g++-posix -O2 -std=c++17 -static -I "$REPO/3rdparty/Vulkan-Headers/include" \
    "$here/pipeline_cost.cpp" -o "$WORK/pipeline_cost.exe" -L "$tmp" -lvulkan-1 -lpsapi
echo "$WORK/pipeline_cost.exe"
