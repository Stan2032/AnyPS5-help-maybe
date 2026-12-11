@relativespace2K re-ran it on 0d71c78 on lavapipe (Mesa 25.2.8 and 26.0.8, LLVM 20.1.2), with the waterfall test's 32-lane gate lowered locally so it runs on lavapipe's subgroups:

- `agc_driver_waterfall_images` passes with `APS5_BINDLESS_IMAGES=1` and with it unset, at 8 and 16 lanes (`LP_NATIVE_VECTOR_WIDTH` 256 and 512), on both Mesa versions: 8 of 8 runs. Every log shows the validation layer (1.4.363.1) inserted and no `VUID-`; the bindless runs set up the heap.
- `ctest -R '^agc_shader_|table|waterfall|disk_cache|bindless'`: 253 of 253 pass (on this base the lavapipe bindless heap tests are skipped since #29676, so the #29543 crash doesn't show up).
- `check_conventions.py` passes.

AI-assisted: yes.
