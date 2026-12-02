# Shared to-do list (all sessions)

Rewritten 2 Dec at Stan's request: one list for the cloud session (CLOUD) and the PC session (PC). Read it at the start of every run, take the first open item you own, write results to data/ or LOG.md, and pull before pushing.

## How items are chosen
- **Impact = open issues one fix resolves.** A title that stops counts more than wrong output, which counts more than slow. All GPUs count more than one vendor.
- **Check what others are doing first**, both before starting and before pushing: open PRs, merged fixes, closed issues. A crowded area is worth working on only if we can add evidence nobody else has, such as hardware or test results.
- **Evidence before claims.** Use ctest counts, name the commits, and measure main against the change. Every claim says where it was measured: lavapipe, RADV through the shim, or GTX 1050.
- **Re-rank** when an item finishes or the survey (SURVEY.md) changes. Stan has the final say on anything pushed or posted.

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
- **Gap we can fill:** 21776's execution test (tests/execution/WaterfallImages.cpp, target agc_driver_waterfall_images_tests) skips when the host subgroup has fewer than 32 lanes. Upstream CI's lavapipe has 8, so CI never executes it; the GTX 1050 has 32.

| # | Owner | Step | Done when |
|---|---|---|---|
| W1 | PC | Build pull/21776/head (d0ac694b301) merged with current main. Run `ctest -R "waterfall|lane_table|agc_shader_memory|agc_shader_disk_cache" -V` with validation (AGENTS.md env), then the same set on plain main. Record per test: pass, fail or skip; whether the waterfall test actually ran; and every VUID- line, especially DerivativeGroupQuads. | data/gtx1050-pr21776-<date>.txt pushed |
| W2 | CLOUD | Read the 21776 review thread (web-fetch): what reviewers still ask for, what is unresolved, and whether any 32-lane or NVIDIA result is already there. | Summary in LOG.md |
| W3 | CLOUD | Check whether 21776's plan covers the 7345 and 28515 chains (7345: ReadFirstLane over a load at an interpolated offset; 28515: a ReadLane/FindILsb loop). Build recompiler tests for those shapes if they can be written without the titles' dumps. | Covered or not covered, with the test |
| W4 | CLOUD | If W1-W3 give evidence the thread lacks, draft one comment on 21776 for Stan. Otherwise draft nothing. | Draft on the comment page, or "nothing to add" |

**Doubts to settle in W:**
- Is 28515 a waterfall at all? We only have the chain text.
- Has 21776 already been proven on 32-lane hardware somewhere in its thread?
- Do the 6191 and 2715 shapes share the mechanism?

## Next (ranked; re-check each against SURVEY.md before starting)
1. **CLOUD: giant compute shaders that stop titles.**
   - Issues: Mafia 12089, Coral Island, FSR4 6118, Jedi 25019/24525, R&C 13538 (~8).
   - Many PRs in flight: 28469, 24523, 28410, 28414, 20519, 28476, 24906/28376, 5925.
   - What we add: measure whether those PRs get Mafia-class modules under the timeouts; our Mesa root cause; fork PRs 5 and 6.
   - First question: does merged 23351 (guest clock held during compute builds) already stop Unreal's watchdog?
2. **CLOUD: CPU submission cost** (~15 slow titles). About 100 PRs in flight; only worth it with a measurement nobody has.
3. **CLOUD: Stan's queue.**
   - After 28235 merges: fork PRs 3 and 4 upstream, then 5 and 6 at his call; PC retests the rebased commits.
   - After 28316 merges: the WaveLdsScope debt follow-up.
4. **Parked, low impact:**
   - f16 NaN repair size (27015): one title, slow only, unclaimed.
   - Note-loop DontUnroll: 22944 removes the loop.
   - Mesa lavapipe uniform-load candidate (COMMENTS.md #3): facts only; Mesa forbids AI-written comments.
5. **Not doable here:**
   - About 31 issues need readings from Sony firmware modules, the largest single cluster.
   - macOS (~8 issues): no Mac.

## Watch (every CLOUD run)
- 28235: if still open after ~3 Dec, draft a one-line review request for Stan.
- 13538: replies to Stan's three comments.
- Mesa: 16737, and MRs on copy_prop_vars / lower_vars_to_ssa.
- Fork branches 3-6 merge clean with main; fork main fast-forward sync.
- Daily: lavapipe ^agc_ on main for new failures (STATE.md has the known list).
- PC: GTX 1050 ^agc_ only when main changes AGC, shader or Vulkan code.

## For the PC
- **W1** above.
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
