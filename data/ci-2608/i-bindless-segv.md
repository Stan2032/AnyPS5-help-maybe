`agc_driver_image_table_bindless`, added with #20519, crashes with a segfault on lavapipe on main ff62088:

- Mesa 25.2.8, 26.0.8 (the CI runner's version) and 26.2.6, LLVM 20.1.2, subgroup size 8: segfault on every run (5 of 5).
- The other 8 `bindless` tests pass, and so does `agc_driver_image_table` (the same program without `APS5_BINDLESS_IMAGES=1`).

Where: gdb puts the fault inside lavapipe's JIT code (no host frames). It happens in `RunPointerTests`, at its fourth `RunPointer` call, the `unbounded` run (`UnboundedPointerCode`, `ImageTable.cpp` line 1783); every `Run*Tests` call before it in the default sequence completes. Setting `Keys[1]` to 0 instead of `0x08000000` locally still crashes at the same call, so it isn't the key whose offset wraps. The validation layer (1.4.363.1) prints nothing before the crash. I haven't looked at the lowering code, and haven't run it on a GPU.

Repro:

```
ANYPS5_REQUIRE_VULKAN=1 VK_ICD_FILENAMES=<path to lvp_icd.json> ctest --test-dir build -R '^agc_driver_image_table_bindless$' --output-on-failure
```

AI-assisted: yes.
