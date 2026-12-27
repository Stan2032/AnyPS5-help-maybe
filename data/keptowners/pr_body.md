### What

`Recorder::KeepBytes` counts an owner once per batch, so most calls find the owner already counted. #27343 changed `keptOwners` from a set to a map, and the call became `keptOwners.emplace(owner, bytes)`. libstdc++ 13 allocates the node before it looks the key up, so each owner that is already counted costs an allocation and a free. This uses `try_emplace`, which looks the key up first.

`agc_driver_draw_allocations` fails on `main` because of it: `draw allocations [recipe auto draw]: call sites allocate 44 times on every warmed draw, more than the 42 this shape makes`. A first-parent bisect ends at 56831c31efc, the merge of #27343; its parent d66624960a7 passes. The four extra allocations are 24 bytes each. With this change the shape makes 40.

### Tested
Linux (Ubuntu 24.04), GCC 13.3, on `main` af263de98c3 and on this change merged onto it. The 29 tests are `agc_driver_draw_allocations`, `agc_recorder_kept_bytes`, `agc_driver_recorder` and `agc_driver_storage_cache*`, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1`, `MESA_SHADER_CACHE_DISABLE=true` and `GALLIUM_OVERRIDE_CPU_CAPS=avx`:

| lavapipe | main | this change |
|---|---|---|
| 25.2.8 | 28 pass, `agc_driver_draw_allocations` fails | 29 pass |
| 26.0.8 | 28 pass, `agc_driver_draw_allocations` fails | 29 pass |
| 26.2.6 | 28 pass, `agc_driver_draw_allocations` fails | 29 pass |

The same 29 tests also pass on 26.0.8 with the validation layer (1.4.363.1) loaded, with no `VUID-` message. A small program that counts allocations shows one for `emplace` with a key that is already in the map, and none for `try_emplace`. `python3 tools/check_conventions.py` passes. Not tested: hardware GPUs, Windows, other standard libraries, any title. I did not measure frame time.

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
