#!/bin/bash
# stock Mesa 26.2.6 lavapipe with another LLVM, to see whether a result depends on code generation: build_llvm.sh 18|19
V=$1; S=/tmp/claude-0/s/148478877255/scratchpad/mesa; cd $S; export PATH=/tmp/claude-0/s/148478877255/scratchpad/bench/work/mesa/venv/bin:$PATH LLVM_CONFIG=/usr/bin/llvm-config-$V
printf "[binaries]\nllvm-config = '/usr/bin/llvm-config-$V'\n" > native$V.ini
[ -d b26.2.6-l$V ] || CC="ccache gcc" CXX="ccache g++" meson setup b26.2.6-l$V mesa-26.2.6 --native-file native$V.ini -Dvulkan-drivers=swrast -Dgallium-drivers=llvmpipe -Dplatforms= -Dllvm=enabled -Dshared-llvm=enabled -Dglx=disabled -Degl=disabled -Dgbm=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dvideo-codecs= -Dbuildtype=release > s26.2.6-l$V.log 2>&1 || { echo STOP meson; tail -3 s26.2.6-l$V.log; exit 1; }
nice -n 10 ninja -C b26.2.6-l$V -j4 src/gallium/targets/lavapipe/libvulkan_lvp.so > n26.2.6-l$V.log 2>&1 || { echo STOP build; grep -m5 error: n26.2.6-l$V.log; exit 1; }
printf '{"ICD":{"api_version":"1.4.0","library_path":"%s"},"file_format_version":"1.0.1"}\n' $S/b26.2.6-l$V/src/gallium/targets/lavapipe/libvulkan_lvp.so > lvp26.2.6-l$V.json
VK_ICD_FILENAMES=$S/lvp26.2.6-l$V.json vulkaninfo --summary 2>/dev/null | grep -E 'driverInfo|deviceName'; echo "LLVM $V DONE $(date -u +%H:%M)"
