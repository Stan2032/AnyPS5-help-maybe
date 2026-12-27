### What

`agc_driver_storage_file_write`, `agc_driver_copy_surface_bytes` and `agc_driver_store_pending_identity` write a storage image on the GPU and then require its result to be still pending. Queue 0's worker stores pending storage-image results after the queues have been idle for 50 ms, so on a busy machine the result can be gone before the check runs, and the test fails.

These tests now run with `APS5_NO_IDLE_STORE=1`, as `HostWriteHook`, `QueuedIndexReadOrder`, `PipelinedFlushReadOrder` and other tests already do. Only test files change.

### Tested

Linux (Ubuntu 24.04), `main` 8fdb3d2486a and this change merged onto it, lavapipe 26.0.8 and 26.2.6, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1`, `GALLIUM_OVERRIDE_CPU_CAPS=avx` and the validation layer (1.4.363.1), which was inserted in every run and reported no `VUID-` message. To force the race I put a 200 ms pause before each pending check (not part of this PR). The counts are the same on both Mesa versions:

| | main | this change |
|---|---|---|
| `storage_file_write`, with the pause | 0 of 5 pass | 5 of 5 pass |
| `copy_surface_bytes`, with the pause | 0 of 5 pass | 5 of 5 pass |
| `copy_surface_bytes_no_alias`, with the pause | 0 of 5 pass | 5 of 5 pass |
| `store_pending_identity`, with the pause | 1 of 5 pass | 5 of 5 pass |
| each of the four, without the pause | 10 of 10 pass | 10 of 10 pass |

So on an idle machine these tests pass on `main` too. `agc_driver_store_pending_identity` failed once without the pause, in a full parallel `agc_` run on 25 December: `store over untracked: the wait ignored its own pending image`. I have not seen the others fail without it.

I looked for more of these on `main` 6abc8797b08 by adding the pause at 114 such checks and running the 297 tests that use those files. Of the tests that failed only with the idle store on, these three and `agc_driver_copy_surface_bytes_no_alias`, which shares `CopySurfaceBytes.cpp`, are the ones this PR covers. `agc_driver_storage_read_during_idle_store` was the other one, and #32766 has changed it since.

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
- [x] GPUs tested: lavapipe only (Mesa 26.0.8 and 26.2.6) on Linux; no hardware GPU
- [x] AI-assisted: yes
