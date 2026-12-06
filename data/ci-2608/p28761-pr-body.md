### What

Takes the sticky bit of `roundedShift`'s 32-bit shift in `DepthConvert.comp` as `(low << 1u) != 0u` instead of `(low & 0x7fffffffu) != 0u`. The two are the same integer test, but lavapipe built with LLVM 19 or later compiles the masked form into a float compare against zero. From Mesa 26.1, llvmpipe runs compute shaders with denormals-are-zero, so a `low` whose bits look like a denormal reads as zero: D16 code 129 converts to D24 0x8100 instead of 0x8101, and `agc_driver_d16_depth_copy` fails. The comment at that line and the debt entry keep the shift form until lavapipe marks its JIT functions with a `denormal-fp-math` attribute.

Fixes the last of #28761's six tests. The issue was closed with #29202, which covers the five f64 tests; `agc_driver_d16_depth_copy` still fails on main with Mesa 26.1 or later.

### Tested

Linux (Ubuntu 24.04), lavapipe with LLVM 20.1.2: Ubuntu's Mesa 25.2.8, Mesa 26.0.8 (the CI runner's), Mesa 26.2.6, and Mesa main 2f052e90 (with two unrelated lavapipe MRs applied). `ctest --test-dir build -R '^agc_driver_d16_depth_copy$' -V` with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1`, `MESA_SHADER_CACHE_DISABLE=true`, `VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation` (layer 1.4.363.1) and `VK_LOADER_DEBUG=layer`, on main 0090424f18b and on this change merged onto it:

- main: passes on 25.2.8 and 26.0.8, fails on 26.2.6 and on Mesa main.
- this change: passes on all four.

Every log of this change shows `Insert instance layer "VK_LAYER_KHRONOS_validation"`, no `was not found but was requested`, and no `VUID-` line. `python3 tools/check_conventions.py` and `python3 tools/debt_fold.py --check` pass. One other open pull request changes `DepthConvert.comp`: #28875 adds a lookup mode for D16S8 storage imports and does not touch `roundedShift`; the two merge cleanly (checked the heads of all 1,623 open pull requests).

### Checklist
<!-- Rules behind each item: https://github.com/boykopovar/AnyPS5/blob/main/CONTRIBUTING.md -->
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: none
- [x] Fixes: #28761 (its last test; the issue was closed with #29202, which covers the other five)
- [x] Unblocks: none
- [x] GPUs tested: lavapipe only (llvmpipe, LLVM 20.1.2, Mesa 25.2.8, 26.0.8, 26.2.6 and main) on Linux; no hardware GPU
- [x] AI-assisted: yes (including the code comment)
