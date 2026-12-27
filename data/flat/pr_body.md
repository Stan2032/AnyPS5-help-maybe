### What

Two test skips are no longer needed on lavapipe:

- `agc_driver_flat_apertures_2`, `_4` and `_5` are skipped on llvmpipe before Mesa 26.2, because they crashed there. Since a121297541b the driver lets llvmpipe unroll the BDA lookup loops, and they no longer crash.
- `agc_driver_flat_aperture_lds_bounds` is skipped when the subgroup has fewer than 32 lanes, so it never runs on lavapipe. It passes there since #28316.

This removes both skips. Only test files change.

### Tested

Linux (Ubuntu 24.04), `main` 8fdb3d2486a and this change merged onto it, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1`, `GALLIUM_OVERRIDE_CPU_CAPS=avx` and the validation layer (1.4.363.1), which was inserted in all runs and reported no `VUID-` message. The 16 tests are `agc_driver_flat_aperture*`:

| lavapipe | main | this change |
|---|---|---|
| 25.2.8 | 12 pass, 4 skipped | 16 pass |
| 26.0.8 | 12 pass, 4 skipped | 16 pass |
| 26.2.6 | 15 pass, 1 skipped | 16 pass |

As a control I set `allowBdaLookupUnroll` to false in `VulkanDevice.cpp`, which is what llvmpipe had before a121297541b. On 25.2.8 and 26.0.8, parts 2, 4 and 5 then segfault, and so do parts 7 and 8. On 26.2.6 all 16 still pass.

On 11 December, on an older `main`, `agc_driver_flat_aperture_lds_bounds` without the skip failed with #28316 reverted (`flat_load_dword is 0x00000000, expected 0x65f51015`) and passed with it.

`python3 tools/check_conventions.py` passes. Not tested: hardware GPUs, Windows.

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
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: lavapipe only (Mesa 25.2.8, 26.0.8 and 26.2.6) on Linux; no hardware GPU
- [x] AI-assisted: yes
