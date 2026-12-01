# TODO (in order)

## Roles (Stan, 2026-12-01: both sessions keep working on a schedule)
- **Cloud session** ("Work session", session_0125gxvaRgLMwjs53eqvUzya): watches upstream and Mesa, keeps the fork branches healthy, syncs fork main, measures on lavapipe and RADV through the drm-shim, drafts comments for Stan, and keeps these notes. Runs every 6 h.
- **PC session** ("AnyPS5 AGC testing on Windows", session_0125gxvd74UvPFHQeoXg7xKv): GTX 1050 / Windows tests on request. It takes work only from "For the PC" below or from a direct message, and pushes results to `data/` here. Nothing for it means it stays idle.
- Neither posts anywhere, opens upstream PRs or merges. Only Stan does.

## For the PC (add an item, then message the PC session)
- **PR 6 on the GTX 1050 (in progress, Dec 1).** Base: main 18913472847 with 640f5e12619 cherry-picked. Compare in build-spvtools (ANYPS5_ENABLE_SPIRV_TOOLS=ON) on both trees; the default build has no SPIR-V Tools, so its 12/16-test runs are not a baseline. Expect main 18 tests (6 targets x 3 modes) and the PR 24; compare the 18 shared ones and report the 6 *_inline separately. Correctness only (pass, 0 VUID-); no speed conclusions from test times. Lavapipe: 24/24. Results go to data/gtx1050-pr6-2026-12-01.txt with commit, build flags and per-test results.
- Note: the scheduled run session does not receive messages, so requests for it go here.

## Cloud
1. **Watch:** #28235 (if still open after ~3 Dec, draft a one-line review request for Stan), #13538 replies to Stan's comments, Mesa 16737, Mesa MRs on copy_prop_vars / lower_vars_to_ssa.
2. **After #28235 merges:** open fork #3 and #4 upstream; then #5 and #6 if Stan agrees. Rebase each first; ask the PC session for an NVIDIA retest of the rebased commits.
3. **Note-loop DontUnroll as a PR?** Held. A one-word change behind the queue; #22944 removes the loop. Revisit if #22944 stalls or closes. Before any PR, run `agc_driver_bda_device` and the BDA ctest set on it.
4. **Mesa candidate** (COMMENTS.md #3, lavapipe unmasked uniform load): minimal repro on current Mesa. Facts only for Stan; Mesa forbids AI-written comments.
5. **After #28316 merges:** follow up on the WaveLdsScope debt entry.
6. **Daily:** re-check for a new AGC failure on `main` (lavapipe).
7. **Next topic, picked 1 Dec:** upstream issue 27015 (Super Meat Boy 3D compute shader: 13,508 code words become 867,946 SPIR-V words, ~13 ms GPU per frame on an RX 6700 XT; the IR grows ~30x at translation, mostly f16 NaN repair). Same class as 13538, where our tools apply. First: is the program dump attached or reproducible with agc_shader_replay; which open PRs already shrink it (the f16 NaN area has many open PRs, so overlap is the main risk). Findings go here for Stan before any branch.
   - Checked and skipped: GT7 layered depth (13219) already has two open PRs (24083, 7256). A GTX 1050 baseline-sweep issue is possible from data/ (Stan's call); a Pascal one already exists (Quadro P3200, 26284).
8. **Next topic** after that, when the queue is quiet: an upstream issue where a title fails in AGC or the shader recompiler and the failure can be reproduced in tests here. Check overlap, then write it here for Stan before starting a branch.

Done: #13538 comments 2, 5 (edited) and 8 posted; GTX 1050 kit, PR runs and flake sweeps (data/); fork PR 6.
