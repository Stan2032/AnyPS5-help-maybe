#!/bin/bash
# build_drm_shim.sh
# Builds Mesa's amdgpu no-op drm-shim, which lets the system RADV driver create pipelines with no AMD GPU present.
# It builds only the shim library, from the Mesa release that matches the installed RADV.
# Needs: curl, a C/C++ toolchain, ninja, python3 with venv, pkg-config, libdrm-dev and glslang-tools
# (glslangValidator), for example `apt-get install libdrm-dev glslang-tools`.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
source "$here/../common.sh"
version="${MESA_VERSION:-$(vulkaninfo --summary 2>/dev/null | sed -n 's/.*driverInfo *= *Mesa \([0-9.]*\).*/\1/p' | head -1)}"
[ -n "$version" ] || { echo "set MESA_VERSION to the installed Mesa version (vulkaninfo --summary shows it)"; exit 1; }
root="$WORK/mesa"
mkdir -p "$root"
[ -f "$root/mesa-$version.tar.xz" ] || curl -sSfL -o "$root/mesa-$version.tar.xz" "https://archive.mesa3d.org/mesa-$version.tar.xz"
[ -d "$root/mesa-$version" ] || tar -xf "$root/mesa-$version.tar.xz" -C "$root"
[ -x "$root/venv/bin/meson" ] || { python3 -m venv "$root/venv" && "$root/venv/bin/pip" install -q meson mako pyyaml packaging; }
if [ ! -f "$root/build/build.ninja" ]; then
    (cd "$root/mesa-$version" && PATH="$root/venv/bin:$PATH" meson setup "$root/build" \
        -Dvulkan-drivers=amd -Dgallium-drivers= -Dtools=drm-shim -Dplatforms= -Dllvm=disabled -Dglx=disabled \
        -Degl=disabled -Dgbm=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dvideo-codecs= -Dbuildtype=release)
fi
ninja -C "$root/build" src/amd/drm-shim/libamdgpu_noop_drm_shim.so
echo "$root/build/src/amd/drm-shim/libamdgpu_noop_drm_shim.so"
