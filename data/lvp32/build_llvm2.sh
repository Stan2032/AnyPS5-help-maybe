#!/bin/bash
MESAV=${2:-26.2.6}
# stock Mesa 26.2.6 lavapipe with another LLVM, to see whether a result depends on code generation: build_llvm.sh 18|19
V=$1; S=/tmp/claude-0/s/148478877255/scratchpad/mesa; cd $S; export PATH=/tmp/claude-0/s/148478877255/scratchpad/bench/work/mesa/venv/bin:$PATH LLVM_CONFIG=/usr/bin/llvm-config-$V
printf "[binaries]\nllvm-config = '/usr/bin/llvm-config-$V'\n" > native$V.ini
[ -d b$MESAV-l$V ] || CC="ccache gcc" CXX="ccache g++" meson setup b$MESAV-l$V mesa-$MESAV --native-file native$V.ini -Dvulkan-drivers=swrast -Dgallium-drivers=llvmpipe -Dplatforms= -Dllvm=enabled -Dshared-llvm=enabled -Dglx=disabled -Degl=disabled -Dgbm=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dvideo-codecs= -Dbuildtype=release > s$MESAV-l$V.log 2>&1 || { echo STOP meson; tail -3 s$MESAV-l$V.log; exit 1; }
nice -n 10 ninja -C b$MESAV-l$V -j4 src/gallium/targets/lavapipe/libvulkan_lvp.so > n$MESAV-l$V.log 2>&1 || { echo STOP build; grep -m5 error: n$MESAV-l$V.log; exit 1; }
printf '{"ICD":{"api_version":"1.4.0","library_path":"%s"},"file_format_version":"1.0.1"}\n' $S/b$MESAV-l$V/src/gallium/targets/lavapipe/libvulkan_lvp.so > lvp$MESAV-l$V.json
VK_ICD_FILENAMES=$S/lvp$MESAV-l$V.json vulkaninfo --summary 2>/dev/null | grep -E 'driverInfo|deviceName'; echo "LLVM $V DONE $(date -u +%H:%M)"
