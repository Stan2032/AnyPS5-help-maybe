# Table-image store size

`apply_store_bench.py <path to core/libs/prx/libSceAgcDriver/tests/ShaderMemory.cpp>` adds a local-only flag to `agc_shader_memory_tests`:

    agc_shader_memory_tests --bench-table-stores <N> <0|1>

It compiles the existing table-image `image_store` program (`verifyImageTableRegistration`) with the store repeated N times (1 = vary the data registers) and prints the SPIR-V word count and recompile time. It measures how emitted size grows with table-image writes (the 873k-word Mafia program in upstream issue 12089 gets 1.36M pre-optimizer words from 28 table-image writes). Do not commit the patched test file.
