### What

Takes the sticky bit of `roundedShift`'s 32-bit shift in `DepthConvert.comp` as `(low << 1u) != 0u` instead of `(low & 0x7fffffffu) != 0u`. The two are the same integer test, but lavapipe built with LLVM 19 or later compiles the masked form into a float compare against zero. From Mesa 26.1, llvmpipe runs compute shaders with denormals-are-zero, so a `low` whose bits look like a denormal reads as zero: D16 code 129 converts to D24 0x8100 instead of 0x8101, and `agc_driver_d16_depth_copy` fails. The comment at that line and the debt entry keep the shift form until lavapipe marks its JIT functions with a `denormal-fp-math` attribute.

This is the last of #28761's six tests. The issue was closed with #29202, which covers the five f64 tests. `agc_driver_d16_depth_copy` also fails on GitHub's runners ([run](https://github.com/Nawid3333/AnyPS5/actions/runs/51812554383), linked from #32766, which leaves this test out).

### Tested

Linux (Ubuntu 24.04), lavapipe with LLVM 20.1.2, on `main` fd67a5410ea and on this change merged onto it. All 238 `agc_` tests with depth, d16, htile or stencil in their name, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1`, `MESA_SHADER_CACHE_DISABLE=true` and `GALLIUM_OVERRIDE_CPU_CAPS=avx`:

| Mesa | main | this change |
|---|---|---|
| 25.2.8 | 221 pass, 17 skip | 221 pass, 17 skip |
| 26.0.8 | 221 pass, 17 skip | 221 pass, 17 skip |
| 26.2.6 | 220 pass, 17 skip, `agc_driver_d16_depth_copy` fails | 221 pass, 17 skip |
| main (27.0-devel) | 220 pass, 17 skip, `agc_driver_d16_depth_copy` fails | 221 pass, 17 skip |

The validation layer (1.4.363.1) was loaded in these runs and gave no `VUID-` message. `python3 tools/check_conventions.py` and `python3 tools/debt_fold.py --check` pass. Not tested: hardware GPUs, Windows, any title.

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
- [x] Fixes: none (the last test of #28761, which is already closed)
- [x] Unblocks: none
- [x] GPUs tested: lavapipe only (Mesa 25.2.8, 26.0.8, 26.2.6 and 27.0-devel) on Linux; no hardware GPU
- [x] AI-assisted: yes (including the code comment)
