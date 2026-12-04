### What
`decodePointSize` reads `PA_SU_POINT_SIZE` (context `0x280`), `PA_SU_POINT_MINMAX` (`0x281`) and `SPI_INTERP_CONTROL_0` (`0x1b5`), but `DrawKeyRegisters` held none of them. The key therefore stayed the same when only these registers changed. A point-list draw that matched a cached draw in every keyed register reused the cached decode, along with its point size, size limits and point-sprite check. The `DrawKeyRegisters` comment calls this a wrong hit.

On `main`, `agc_driver_draw_cache_reuse` already runs with `APS5_VERIFY_DRAW_RECIPE=1` and prints:
```
[draw-cache] verify: the decoders read context register 0x1b5, which DrawKeyRegisters lacks
[draw-cache] verify: the decoders read context register 0x280, which DrawKeyRegisters lacks
[draw-cache] verify: the decoders read context register 0x281, which DrawKeyRegisters lacks
```
The test only fails on `FATAL:`, so these lines did not fail it.

This change:
- Widens `{0x1b3, 2}, {0x1b6, 3}` to `{0x1b3, 6}`, which adds `0x1b5`.
- Widens `{0x282, 1}` to `{0x280, 3}`, which adds `0x280` and `0x281`.

The table goes from 53 to 52 ranges.

Two tests are added:
- `agc_driver_graphics` decodes a register-sized point list with `SPI_INTERP_CONTROL_0` set under the register read log, and requires every read to be in `DrawKeyRegisters`.
- `agc_driver_register_key` requires each of the three registers to change `RegisterStateKey`, and the incremental and full fingerprints to agree.

### Tested
Linux 6.18, lavapipe (llvmpipe, Mesa 25.2.8, LLVM 20.1.2), upstream `main` 1f27e2abfa5 compared with this branch on the same machine.

- **New tests on `main`:** both fail.
  - `agc_driver_graphics`: `DrawKeyRegisters lacks a register a point list decode reads: context 640`
  - `agc_driver_register_key`: `a point register the draw decoders read did not change the draw key`
- **New tests with this change:** both pass.
- **Mutation check:** I put back either half of the change separately (`{0x282, 1}`, or `{0x1b3, 2}, {0x1b6, 3}`). Each time both tests failed, at context 640 and 437 respectively.
- **`agc_driver_draw_cache_reuse`:** the `DrawKeyRegisters lacks` lines go from 18 on `main` to 0, across the 41-test focused set below.
- **Full `ctest -R '^agc_'` (2321 tests):** the results match `main` except for two tests that fail intermittently on `main` too.
  - `agc_driver_draw_recipe_data` is the deferred-release race fixed by #28235.
  - `agc_driver_msaa_resolve_publication_order` fails 6 of 20 runs on `main` and 3 of 12 with this change, both with `the guest arena gave no resolve destination below a multisampled source`.
- **Validation protocol:** I ran the same focused tests on `main` and on this change with `ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer` and validation layer 1.4.363.1. The test regex covered `draw_cache*`, `register_key`, `graphics*`, `uniform_indirect_records_*`, `draw_data_hit_user_words*`, `draw_recipe_*`, `vertex_point_size`, `inactive_vertex_point_size` and `msaa_resolve_publication_order`.
  - `main`: 41/41 passed. The loader inserted the layer 72 times, never logged `was not found but was requested by env var VK_INSTANCE_LAYERS`, and the log has 0 `VUID-` lines.
  - This change: 41/41 passed, 72 layer inserts, and 0 `VUID-` lines.
- **NVIDIA hardware, Dec 1:** NVIDIA GeForce GTX 1050 (the machine's only Vulkan device), driver 582.67, Vulkan 1.4.312, validation layer 1.4.363, Windows 11, built with WinLibs GCC 15.2.0. This branch is 107 commits behind `main`, so I applied its commit onto `main` 483b81fb5a4 and compared that with `main` 483b81fb5a4 on the same machine; the branch head itself was not built. Every run used `ANYPS5_REQUIRE_VULKAN=1 ANYPS5_NO_SHADER_CACHE=1 VK_INSTANCE_LAYERS=VK_LAYER_KHRONOS_validation VK_LOADER_DEBUG=layer`, each run's log shows the loader inserting the layer and none reports it missing, and no log has a `VUID-` line.
  - `agc_driver_graphics`, `agc_driver_register_key` (which hold the new checks) and `agc_draw_snapshot_epoch`: 3/3 pass on `main` and 3/3 with this change.
  - The 27 tests matching `draw_cache|draw_key|register_key|agc_driver_graphics`: 27/27 on both.
- **Checks:** `tools/check_conventions.py` passes. `tools/pr_overlap.py --branch` could not confirm 52 PRs that conflict with `main`, so I compared each one by hand.
  - #22439 also edits the `DrawKeyRegisters` line. It adds `0x290`, so the two would conflict textually but not functionally.
  - #25557 adds its own `DrawKeyCovers` check for PS4 depth registers.
  - No open PR adds `0x1b5`, `0x280` or `0x281` to the key.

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
- [x] GPUs tested: lavapipe (llvmpipe, Mesa 25.2.8, LLVM 20.1.2), Linux 6.18; NVIDIA GeForce GTX 1050 (driver 582.67), Windows 11, with this commit applied onto a newer `main`
- [x] AI-assisted: yes


---
_Generated by [Claude Code](https://claude.ai/code)_
