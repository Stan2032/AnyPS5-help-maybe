# Shared to-do list (all sessions)

Rewritten 2 Dec at Stan's request: one list for the cloud session (CLOUD) and the PC session (PC). Read it at the start of every run, take the first open item you own, write results to data/ or LOG.md, and pull before pushing.

## How items are chosen
- **Impact = open issues one fix resolves.** A title that stops counts more than wrong output, which counts more than slow. All GPUs count more than one vendor.
- **Check what others are doing first**, both before starting and before pushing: open PRs, merged fixes, closed issues. A crowded area is worth working on only if we can add evidence nobody else has, such as hardware or test results.
- **Evidence before claims.** Use ctest counts, name the commits, and measure main against the change. Every claim says where it was measured: lavapipe, RADV through the shim, or GTX 1050.
- **Re-rank** when an item finishes or the survey (SURVEY.md) changes. Stan has the final say on anything pushed or posted.

- **No title runs here:** Stan has no game or firmware dumps. Prefer work that tests, synthetic shaders or files shared in issues can settle. For title checks, ask in the thread for the reporter's capture (APS5_DUMP_SHADERS and friends), as on 28515.
## Roles
- **CLOUD** (session_0125gxvaRgLMwjs53eqvUzya, every 6 h): survey, code, lavapipe and RADV-shim measurements, fork branches, comments drafted for Stan, these notes.
- **PC** (Stan's GTX 1050, Windows 11; the daily task "anyps5-pc-gpu-watch" plus the interactive session "AnyPS5 AGC testing on Windows", session_0125gxvd74UvPFHQeoXg7xKv): real-GPU runs, items marked PC. The scheduled run does not receive messages, so requests for it go here.
- Neither session posts anywhere, opens upstream PRs or merges.

## Now (one focus)
**W. Waterfall loops over per-lane T#.** One recompiler capability; without it, titles abort on every GPU.
- **Issues:**
  - 7345 (RE4): abort, analysed in the issue as a waterfall.
  - 28515 (PPSA01859): abort on main 483b81fb5a4, reported 1 Dec. Its chain has ReadLane and FindILsb, so it is probably a waterfall too.
  - Less sure: 6191, 15780 (a slow fallback, not an abort), 2715, 7459, 21586.
- **History:** first landed as f234476b2, then reverted in 353094a25 (14 Oct) for VUID-StandaloneSpirv-DerivativeGroupQuadsKHR-10151 in agc_driver_waterfall_images.
- **Live PR: 21776** (relativespace2K): opened 16 Nov, 35 comments, head d0ac694b301 of 28 Nov, merges clean with main.
  - 6488 is abandoned: head of 19 Oct, conflicts in 8 files.
- **Checked 2 Dec (W2 done):** 21776 is open, not merged, not draft (labels: unblocks title, review queue). MarcZX10 approved on 20 Nov and re-reviewed through 28 Nov with no blocking findings. No maintainer has commented yet. It was already run on 32-lane hardware with 0 VUIDs and no DerivativeGroupQuads: GTX 1050 Ti, RTX 2060, RTX 4060, RTX 5070 Ti, plus RADV on RX 7900 XT and RX 9070 XT. So our GTX 1050 run (old W1) would add nothing: **W1 cancelled.** No title has been run on the branch.
- **28515 is not covered by 21776:** the reporter merged 21776 onto main locally (836c2a6be4) and PPSA01859 still aborts with the same error. oneandonlydean (collaborator) replied that it "does not cover this case" and kept the issue open. Nobody has the program: there is no dump in the thread.
- **Why the match might fail:** 21776's MatchLaneTableRead accepts ReadLane/ReadFirstLane over [SelectU32(c, ] CompositeExtract(LoadBufferU32xN) [, other]). The visible part of the 28515 chain has that inner shape (ReadLane(SelectU32(LogicalAnd, CompositeExtractU32x4(LoadBufferU32x4, ...), Phi), FindILsb32(Phi))), so the rejection is probably later (MayHoldDescriptor, the loop-carried Phi, or the long condition). Unproven without the request.

| # | Owner | Step | Done when |
|---|---|---|---|
| W3 | Stan | Post COMMENTS.md #9 on 28515, asking for `APS5_DUMP_SHADERS=failed` (the shader_<address>_failed.req file). Re-read the thread first. | **Done 2 Dec 12:22 UTC** |
| W4 | CLOUD | When a .req appears on 28515 (or 7345): replay with agc_shader_replay on main and on 21776; find the exact check that rejects it; write the smallest change plus a test; offer it to the 21776 author, or as a follow-up PR if 21776 merges. | Root cause named, with a replay |
| W5 | CLOUD | Done 2 Dec: shape read from the full chain in the issue body (below). A synthetic test would be guesswork without the request, so it waits for the .req. | Done |

**28515 shape (from the full chain in the issue body, 2 Dec):**
- T# dword 0 = ReadLane(SelectU32(c, CompositeExtractU32x4(LoadBufferU32x4(handle, index, imm, imm, pred), imm), Phi), FindILsb32(Phi of ballot masks)).
- The load's index is loop-carried: a Phi of SelectU32 over ReadConstBuffer (s_buffer_load) at pc 0x113c, 0x1144 and 0x11ac. Their offsets are BitwiseAnd32(ReadLane(X, FindILsb32(mask)), imm), plus an IAdd32 at 0x113c.
- So this is two-level and bindless-like: a scalar record lookup keyed by one waterfall lane gives an index; a vector load at that index gives the T#; ReadLane makes it uniform. 21776's tests use a lane-varying load offset; this index is uniform per iteration and chained, which is the likely reason it is rejected. Confirm with the .req.

**Doubts to settle in W:**
- Is 7345 (RE4) covered by 21776? Its body says 7345 is "the shape" it covers, but nobody has run RE4 on the branch.
- Do the 6191 and 2715 shapes share the mechanism?

**Before Stan opens the 28515 PR (page "Waiting" ticket 1):** merge 21776's current head into topic/shader-lane-table-observed-loads (it lacks d5b1ba7, FormatVersion 100), re-run setup/audit.sh and the rivals replay (scratchpad rivals.sh) on that day's main, refresh the "Re-checked on" line, re-run main's check_conventions --title --body. Before PR 5 goes upstream: say which of PR 5 / 22944 goes first (they conflict in SpirvBdaRead.cpp).

## Next (ranked; re-check each against SURVEY.md before starting)
1. **CLOUD: giant compute shaders that stop titles.**
   - Issues: Mafia 12089, Coral Island, FSR4 6118, Jedi 25019/24525, R&C 13538 (~8).
   - Many PRs in flight: 28469, 24523, 28410, 28414, 20519, 28476, 24906/28376, 5925.
   - What we add: measure whether those PRs get Mafia-class modules under the timeouts; our Mesa root cause; fork PRs 5 and 6.
   - **Measured 2 Dec (data/table-image-stores-2026-12-02.txt):** PR 28469's shared mode-switch functions also cover table-image writes, the 12089 shape. 28 stores: 3,282,437 to 83,623 words. RADV create: 7.1-9.7 s to 2.3-3.2 s; peak 303 to 222 MiB. No copy_prop blow-up. Comment drafted (COMMENTS.md #10). Next: watch 28469 for a Mafia replay or merge; then re-check what's left of 12089 (its 61 later 100-250k-word programs are buffer-load heavy, not table images).
   - Checked 2 Dec: 23351's clock pause is opt-in (`APS5_PAUSE_CLOCK_FOR_PIPELINES=1`) and covers compute builds only. Timed waits keep real time, so Mafia is not fixed by default. Nobody has reported trying it on 12089.
2. **CLOUD: CPU submission cost** (~15 slow titles). About 100 PRs in flight; only worth it with a measurement nobody has.
3. **CLOUD: Stan's queue.**
   - After 28235 merges: fork PRs 3 and 4 upstream, then 5 and 6 at his call; PC retests the rebased commits.
   - After 28316 merges: the WaveLdsScope debt follow-up.
4. **Parked, low impact:**
   - f16 NaN repair size (27015): closed 3 Dec, not worth it. The reporter corrected on 25 Nov that the NaN repair is only about 7% of the module (867,946 to 805,807 words without it), while about 75% of the IR is f16 ALU emulated in f32, because that GPU lacks VK_KHR_shader_fma (exact FMA emulation; 15343 covers the native path). NaN speculation (`APS5_NAN_SPECULATION`, opt-in) already skips packed-f16 repairs, and an f16 NanPayloadEliminator would remove even less: the f32 one removed 66 of 1,361 selects in its tests, since stores observe payloads.
   - Note-loop DontUnroll: 22944 removes the loop.
   - Mesa lavapipe uniform-load candidate (COMMENTS.md #3): closed 3 Dec. Already filed upstream as Mesa work item 16728 (by an AnyPS5 contributor, from 11301), with open fix MR !45970 ("gallivm: fix uniform global loads under an empty exec mask").
5. **Not doable here:**
   - About 31 issues need readings from Sony firmware modules, the largest single cluster. REVERSE_ENGINEERING.md: work only from firmware you own (your own console's dump). Stan has none (2 Dec), so this stays parked.
   - macOS (~8 issues): no Mac.

4b. **Homebrew title runs on the PC (proposed 3 Dec; needs Stan's go-ahead and the packages).** Upstream's catalog (`tools/titles.json`, 73 entries) lists freely available homebrew, which `tools/title_run.py` relinks and runs with FPS and shader stats (docs/dev/TRACING.md). No dumps needed. Open issues on catalog titles: VLC PPSA85300 (3), XPSemu PPSA97358 (3), SuperTuxKart PPSA69421 (2), FSR4 Showcase PPSA99011 (6118, compile-time giving up), DOOM PPSA99666 (1). Afterglow PPSA47770 has a 2.5M-word pixel shader (our area). Smoke set: DriftCheck, DOOM, Jelly5, SymphonyStation5, PS5SX2, VLC. First step: find each package's official source (the project's own releases) and check its licence; then the PC session runs `title_run.py --games <dir>` on main.
   - Cloud feasibility (checked 3 Dec): Xvfb and lavapipe are installed, so homebrew can run here in software. Release zips are on GitHub releases, which this session can't download (403). git clones and raw.githubusercontent.com do work, so source is reachable, but building the GPU-heavy ones means cross-building their bundled Mesa/OpenGL stacks (ps5-opengl, PS5_Vulkan): too heavy. Practical path: the PC downloads the GPL release zips and pushes them to a branch the cloud fetches (needs Stan's OK). Titles bundling PS5_Mesa abort on lavapipe (11301) until Mesa merges !45313 (1-bit mesh outputs) and !45970 (empty-exec global loads), both open; build a local lavapipe with both to run them here.
   - Sources: XPSemu ZiZc3/XPSemu (GPL-3.0, bundles PS5_Vulkan RADV); Afterglow DevvNirvana/afterglow (PPSA47770, GPL-3.0, ps5-opengl, the 2.5M-word pixel shader) and HaydenGriffin/afterglow-ps5 (PPSA99481); Jelly5 02dnot/Jelly5 (PPSA99505, GPL-3.0). All build with the public ps5-payload-dev SDK, with no Sony SDK.
   - **Download list (3 Dec; IDs checked against tools/titles.json; licence from GitHub).** Stan downloads each project's latest release zip from its own Releases page and uploads it here. Priority:
     1. Afterglow, DevvNirvana/afterglow, PPSA47770.zip, GPL-3.0: the 2.5M-word pixel shader (our area).
     2. XPSemu, ZiZc3/XPSemu, PPSA97358, GPL-3.0: 3 open issues (5437, 23642, 11301); bundles PS5_Vulkan RADV, so it needs a lavapipe with Mesa !45313 and !45970.
     3. FSR4 Showcase, BlackBearRevived/ps5-fsr4, PPSA99011, GPL-3.0: 6118 (giant compute builds).
     4. VLC, ZiZc3/VLC, PPSA85300, GPL-3.0: 3 open issues; smoke set.
     5. DOOM, lowbit/ps5-doom, PPSA99666.zip, GPL-2.0: linuxdoom on AGC compute; smoke set.
     6. DriftCheck, felipemelchior/driftcheck5, PPSA98766.zip, GPL-3.0: smoke set (smallest import table).
     7. SymphonyStation5, TsvetomirGT/SymphonyStation5, PPSA17641.zip, GPL-3.0: smoke set.
     8. PS5SX2, Swordpdf/PS5SX2, PPSA99203, GPL-3.0: smoke set (most libc imports).
     9. Jelly5, 02dnot/Jelly5, Jelly5-<version>.zip (folder PPSA99505), GPL-3.0: smoke set.
     10. SuperTuxKart, Marice/stk-ps5, PPSA69421.zip, GPL-3.0: 2 perf issues.
     - Left out: vkQuake (mihawk-99/PS5_vkQuake, PPSA99010): no licence in the repo, and it needs id's shareware pak.

## Watch (every CLOUD run)
- 28235: no review request (decided 3 Dec). The `review queue` label is automatic: an hourly job labels the oldest 30 PRs that need no author work. 28235 has two approvals and no change requests but isn't labelled yet, probably because of its age, as merges dropped from about 100/day (28 Nov) to 6-9/day (1-2 Dec). Re-check when merges pick up; if it's still not labelled with older PRs cleared, Stan can run `python3 tools/pr_ready.py --explain 28235` (needs an authenticated gh; GraphQL).
- 13538: replies to Stan's three comments.
- 28761 (Stan's issue, 3 Dec): six AGC tests fail on lavapipe from Mesa 26.1 on (Mesa 76cdbcb9 FTZ/DAZ). Watch for replies or a PR; data/lavapipe-mesa261-f64-denormals-2026-12-03.txt has the evidence. Maintainer asked for the small roundedShift PR: branch fix/agc-depth-convert-sticky-bit is ready locally; it needs Stan's comment line and his OK to push, then he opens the PR (page ticket). The f64 prototype (pr/agc-denorm-flush-probe.md) waits: the maintainer keeps the f64 tests in the issue. Mesa fix candidate is tested (data/lavapipe-daz-miscompile/); Stan decides when to submit it.
- 28476: Stan posted RADV memory numbers on 3 Dec 00:43 UTC; watch for the author's answer on per-driver estimates.
- 28515: Stan asked for the failing .req on 2 Dec (thread at 4 comments, 12:22 UTC). When a file appears, start W4.
- Mesa: 16737, and MRs on copy_prop_vars / lower_vars_to_ssa.
- Fork branches 3-6 merge clean with main; fork main fast-forward sync.
- Daily: lavapipe ^agc_ on main for new failures (STATE.md has the known list).
- PC: GTX 1050 ^agc_ only when main changes AGC, shader or Vulkan code.

## For the PC
- **W6 (3 Dec): run the waterfall image test on the GTX 1050** for the 28515 follow-up. Branch `topic/shader-lane-table-observed-loads` (on the fork, 907e602; fork draft PR 8): 21776's head d0ac694 plus two commits. Build `agc_driver_waterfall_images_tests` and run `ctest -R '^agc_driver_waterfall_images$' -V` with the AGENTS.md validation env (layer >= 1.4.335). Expect "waterfall image tests passed", including the two new cases (skipped lanes keep a T#; v_cmp mask compares), and no VUID. Also run it on 21776's head d0ac694 alone: the two new cases should fail there. Lavapipe here has 8-lane subgroups, so the test skips. Report to data/28515-waterfall-lane-tables/.
- Fetch of three 13538 comments: cancelled 2 Dec; Stan supplied the page as a PDF.
- W1 (GPU run of 21776) cancelled 2 Dec: already covered on GTX 1050 Ti, RTX 2060/4060/5070 Ti in the PR thread.
- **PR 6 on the GTX 1050** (in progress since 1 Dec).
  - Base: main 18913472847 with 640f5e12619 cherry-picked.
  - Compare both trees in build-spvtools (ANYPS5_ENABLE_SPIRV_TOOLS=ON). The default build has no SPIR-V Tools, so its 12/16-test runs are not a baseline.
  - Expect 18 tests on main (6 targets x 3 modes) and 24 with the PR. Compare the 18 shared ones and report the 6 *_inline tests separately.
  - Correctness only (pass, 0 VUID-); draw no speed conclusions. Lavapipe: 24/24.
  - Results: data/gtx1050-pr6-2026-12-01.txt, with the commit, build flags and per-test results.

## Corrections made while rewriting (2 Dec)
- 6488 is abandoned, not stalled; 21776 is in active review.
- Baseline-sweep repeats:
  - store_over_untracked was fixed by 22764 (merged 27 Nov).
  - image_sample_lod_clamp's issue 23232 closed 30 Nov.
  - Several other repeats are environment skips, not failures.
- "4 clear waterfall titles" was too strong: one is analysed as a waterfall (7345), one probably is (28515), and the rest are unconfirmed.

Done: 13538 comments 2, 5 (edited) and 8 posted; GTX 1050 kit, PR runs and flake sweeps (data/); fork PR 6; PR 5 description has the NVIDIA results.
