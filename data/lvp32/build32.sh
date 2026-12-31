#!/bin/bash
# private 32-lane lavapipe for compute tests only: LP_NATIVE_VECTOR_WIDTH=1024, asserts on. Never evidence for a real device.
S=/tmp/claude-0/s/148478877255/scratchpad/mesa; cd $S; export PATH=/tmp/claude-0/s/148478877255/scratchpad/bench/work/mesa/venv/bin:$PATH LLVM_CONFIG=/usr/bin/llvm-config-20
[ -d b32l ] || CC="ccache gcc" CXX="ccache g++" meson setup b32l mesa-26.2.6-32l --native-file native.ini -Dvulkan-drivers=swrast -Dgallium-drivers=llvmpipe -Dplatforms= -Dllvm=enabled -Dshared-llvm=enabled -Dglx=disabled -Degl=disabled -Dgbm=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dvideo-codecs= -Dbuildtype=release -Db_ndebug=false > s32l.log 2>&1 || { echo STOP setup; tail -5 s32l.log; exit 1; }
nice ninja -C b32l -j4 src/gallium/targets/lavapipe/libvulkan_lvp.so > n32l.log 2>&1 || { echo STOP build; grep -m5 error: n32l.log; exit 1; }
printf '{"ICD":{"api_version":"1.4.0","library_path":"%s"},"file_format_version":"1.0.1"}\n' $S/b32l/src/gallium/targets/lavapipe/libvulkan_lvp.so > lvp32l.json
for w in 256 512 1024; do echo "$w: $(LP_NATIVE_VECTOR_WIDTH=$w VK_ICD_FILENAMES=$S/lvp32l.json vulkaninfo 2>/dev/null | grep -m1 -E '^\s*subgroupSize ')"; done; echo DONE
