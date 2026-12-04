### What

Two commits on top of #21776 for waterfall loops it still refuses, which stop PPSA01859 in #28515:

- `fix(shader)`: #21776 refuses a per-lane T# table column whenever the skipped lanes' descriptor VGPRs might hold a descriptor. This accepts it when a wave32 proof shows that only lanes which did the load reach the image (through LogicalAnd, lane-bit tests, `BitwiseAnd32` masks, word 0 of `Ballot`, and loop phis by induction). Waterfalls that compare the T# dwords with `v_cmp` masks and `s_and_saveexec` now yield their equalities. Wave64 keeps the refusal.
- `test(shader)`: `StaleSkippedWave32` and `BallotCompareWave32` in `WaterfallImages.cpp`, each needing one of the two changes.

Details: https://github.com/boykopovar/AnyPS5/discussions/21176#discussioncomment-20115590

### Tested

- eudaryon merged the branch into main 192c4e4: PPSA01859 gets past the #28515 error and presents in-game frames (https://github.com/boykopovar/AnyPS5/issues/28515#issuecomment-7393089970).
- `agc_shader_replay` of eudaryon's `shader_217207ec00_failed.req`: main and main with #21776 fail with `GetImageResource dword 0`; with the commits it passes resource analysis and `--prepare` builds the shader (1,834,616 SPIR-V words). Re-checked on main 5ff6ec43658.
- Every `WaterfallImages` case compiled for a 32-lane target on lavapipe: the two new cases are refused without the commits and accepted with them; `StaleWave32`, `MaskedStaleWave32`, `SevenDwordsWave32`, `OutsideWave32` and `StoreWave32` stay refused; the others (including `PartialWave64`) don't change.
- With its 32-lane gate lowered, `agc_driver_waterfall_images` runs and passes at 8 and 16 lanes on lavapipe (LLVM 20.1.2), validation layer 1.4.363.1, no `VUID-`; without the commits it fails at `StaleSkippedWave32`.
- `^agc_` on lavapipe 25.2.8: only failures main already has. `check_conventions.py` passes.
- Other open PRs on this path, replayed the same way on main 5ff6ec43658: #28773 and #28242, alone or with #21776, still fail with `GetImageResource dword 0`; #6488 and #10193 conflict with main.
- Not fixed: Watch Dogs: Legion's `e001c80100` (#21176) still stops at a nested waterfall.

### Checklist
<!-- Rules behind each item: https://github.com/boykopovar/AnyPS5/blob/main/CONTRIBUTING.md -->
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: #21776
- [x] Fixes: Fixes #28515
- [x] Unblocks: PPSA01859 #9093
- [x] GPUs tested: lavapipe (llvmpipe, LLVM 20.1.2, Mesa 25.2.8) on Linux here; eudaryon's PPSA01859 run (GPU not stated)
- [x] AI-assisted: yes
