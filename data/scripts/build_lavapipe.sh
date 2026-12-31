#!/bin/bash
# lavapipe only, headless, LLVM 20
S=/tmp/claude-0/s/148478877255/scratchpad/mesa; cd $S; V=/tmp/claude-0/s/148478877255/scratchpad/bench/work/mesa/venv/bin; export PATH=$V:$PATH LLVM_CONFIG=/usr/bin/llvm-config-20
printf "[binaries]\nllvm-config = '/usr/bin/llvm-config-20'\n" > native.ini
for v in 26.0.8 26.2.6; do meson setup b$v mesa-$v --native-file native.ini -Dvulkan-drivers=swrast -Dgallium-drivers=llvmpipe -Dplatforms= -Dllvm=enabled -Dshared-llvm=enabled -Dglx=disabled -Degl=disabled -Dgbm=disabled -Dopengl=false -Dgles1=disabled -Dgles2=disabled -Dvideo-codecs= -Dbuildtype=release > s$v.log 2>&1 || { echo "STOP setup $v"; tail -5 s$v.log; continue; }
nice ninja -C b$v -j4 src/gallium/targets/lavapipe/libvulkan_lvp.so > n$v.log 2>&1 || nice ninja -C b$v -j4 > n$v.log 2>&1 || { echo "STOP build $v"; grep -m3 error: n$v.log; continue; }
so=$(find $S/b$v -name 'libvulkan_lvp.so' | head -1); printf '{"ICD":{"api_version":"1.4.0","library_path":"%s"},"file_format_version":"1.0.1"}\n' $so > lvp$v.json; echo "$v $so $(VK_ICD_FILENAMES=$S/lvp$v.json vulkaninfo --summary 2>/dev/null | grep -m1 driverInfo)"; done; echo MESA DONE
