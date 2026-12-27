### What

`PrepareDrawBindings` notes the copy it made of a read-only draw input under the stamp `{TrackerGeneration, CollectEpoch, allocations generation}`. Later draws reuse that copy while the stamp is the same. For small uploads the note is skipped when the collect epoch is 0, but a copy from `ReusableDrawSnapshot` or a new buffer (`!uploaded`) is noted anyway.

`CollectEpoch()` is 0 with `APS5_NO_COLLECT_MEMO=1`, and on a thread that has not bumped or adopted an epoch. The epoch is what separates a draw from later CPU stores, so without one the stamp stays the same after a store, and later draws read the copy from before it.

This notes a copy only when there is a collect epoch. Without one, each draw copies a small input again and takes a larger one through `ReusableDrawSnapshot`, which checks the range's collect generation.

The new test `agc_draw_snapshot_epoch_no_collect_memo` runs the existing `--draw-snapshot-epoch-only` case with `APS5_NO_COLLECT_MEMO=1`. The two checks there that a second draw reuses the copy now apply only when there is a collect epoch. The checks on the drawn bytes are unchanged.

### Tested

Linux (Ubuntu 24.04), this change merged onto `main` 8fdb3d2486a. The control is the same tree with `main`'s condition put back in `ShaderResources.cpp`, so its driver is `main`'s. Tests: `^agc_(driver_recorder|draw_snapshot.*|draw_input.*|owned_.*|draw_inputs_.*|untracked_forget|idle_publish_wait|recorder_.*)$`, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1` and `GALLIUM_OVERRIDE_CPU_CAPS=avx`:

| lavapipe | control | this change |
|---|---|---|
| 25.2.8 | 33 pass, 3 skip, the new test fails | 34 pass, 3 skip |
| 26.0.8 | 33 pass, 3 skip, the new test fails | 34 pass, 3 skip |
| 26.2.6 | 33 pass, 3 skip, the new test fails | 34 pass, 3 skip |

The control fails with `a draw snapshot does not hold the guest bytes of its draw`. The new test and `agc_draw_snapshot_epoch` also passed three more runs on each version. The validation layer (1.4.363.1) was inserted in every test that starts Vulkan (three `agc_recorder_*` tests do not), with no `VUID-` message.

On 1 December an earlier version of the driver change and the new test also passed on an NVIDIA GeForce GTX 1050 (driver 582.67, Windows 11), applied onto `main` 483b81fb5a4. I have not repeated that on current `main`.

I found this with the `APS5_NO_COLLECT_MEMO` switch, not in a title. I have not measured how often a title's draw threads run without an epoch, or the cost of the extra check there. `python3 tools/check_conventions.py` passes.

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
- [x] GPUs tested: lavapipe (Mesa 25.2.8, 26.0.8 and 26.2.6) on Linux; NVIDIA GeForce GTX 1050 (driver 582.67, Windows 11) on 1 December, on an older `main`
- [x] AI-assisted: yes
