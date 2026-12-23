@THEMANnt @relativespace2K a version of that check, on top of affefa7: https://github.com/Stan2032/anyps5-help-maybe/commit/3b0a175cf58a9bea2785dc7509536db13e661eb1 (branch `prep/21776-nonuniform-chain`, test files only).

- New `tests/SpirvNonUniformChain.hpp`: `ScanNonUniformChains` follows each image instruction's image operand back through `OpSampledImage` (both operands), `OpImage`, `OpLoad` and `OpCopyObject` to an `OpAccessChain`, and counts the table accesses whose every link is decorated `NonUniform`.
- `DecoratesNonUniform` in `WaterfallImages.cpp` and the lane image table check in `ShaderMemory.cpp` now require at least one such access.
- The lane image table check also moves every `NonUniform` decoration of its module to the `OpTypeVoid` ID: the old `ScanTableSpirv` still reports `nonUniform`, the new scan finds no decorated chain.

Checked on `main` 91ea4e5 + affefa7 + that commit, lavapipe from Mesa 25.2.8 and 26.0.8 with the validation layer loaded: of the 52 tests matching `agc_shader_memory|agc_shader_lane_table|agc_shader_bindless|agc_shader_disk_cache|agc_driver_image_table|agc_driver_waterfall_images`, 47 pass and 5 skip on both: `agc_driver_waterfall_images` at its 32-lane gate, and the four `agc_driver_image_table_*` cases that llvmpipe skips for #29543. There are no `VUID-` lines, and `tools/check_conventions.py` passes. As a mutation, I removed the four `DecorateTableNonUniform(state, pointer)` calls in `SpirvDescriptors.cpp` (the loaded images keep theirs): `agc_shader_memory` and `agc_driver_waterfall_images` (with its lane gate lowered to run on llvmpipe) both still pass with the current checks and both fail with this one.

It changes test files only. If you'd rather not move the approved head, it works as a follow-up after merge just as well.

AI-assisted: yes.
