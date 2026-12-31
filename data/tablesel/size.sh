#!/bin/bash
# finished store module size: fix, then main's recompiler
S=/tmp/claude-0/s/148478877255/scratchpad; cd $S/ts; T=core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp; BASE=$(git merge-base upstream/main HEAD)
python3 - <<'PY'
p='core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp'; s=open(p).read(); a='    const auto store = CompileTable(TableRequest(storeCode, userData));\n'; assert s.count(a)==1
open(p,'w').write(s.replace(a,a+'''    {
        const auto w = store.result->spirv.Words(); std::size_t writes = 0, selects = 0;
        for (std::size_t c = 5; c < w.size(); c += w[c] >> 16u) { writes += (w[c] & 0xffffu) == spv::OpImageWrite; selects += (w[c] & 0xffffu) == spv::OpSelect; }
        std::printf("PROBE words=%zu writes=%zu selects=%zu\\n", w.size(), writes, selects);
    }
'''))
PY
b=build/tests/agc_shader_memory_tests
one(){ nice ninja -C build agc_shader_memory_tests > $S/sz_$1.b 2>&1 || { echo "$1 BUILD FAILED"; grep -m3 error: $S/sz_$1.b; return; }; ANYPS5_NO_SHADER_CACHE=1 timeout 300 $b > $S/sz_$1.log 2>&1; echo "$1 rc=$? $(grep PROBE $S/sz_$1.log)"; }
one fix; git checkout -q $BASE -- core/shader; one main; git checkout -q -f HEAD; git status --short --ignore-submodules | head -3; echo SIZE DONE
