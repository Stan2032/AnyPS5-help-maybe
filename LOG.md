# Log

Newest first. One entry per decision or result. Keep each short.

## 2026-12-04
- **#28866 by 17:00 UTC 4 Dec:** JJenkx (issuecomment-7413469768): Windows 11, RX 6700 XT, head 170db3b, all 50 tests (waterfall, disk cache, shader memory) pass 3/3, none skipped; the "5 POSIX-only lines" are the non-Windows halves of _WIN32 branches (unistd/dup) in WaterfallImages.cpp. MarcZX10 (review 6187385689): nothing required, no findings. CodeRabbit (review 6187624929): one Minor finding on 21776's lane-keyed table path (AGC given the guest descriptor heap's full size instead of the captured record extent; up to 64 MiB tracking/copy), "No concrete merge-blocking defect"; not in our two commits. Overlap bot table posted (usual). No reply needed.
- **#28866 reviews (4 Dec ~13:50 UTC):** MarcZX10 reviewed (pullrequestreview-6187385689): no blocking or non-blocking findings; ShaderMemory.cpp (21776's) not inspected in full; no tests run. CodeRabbit still processing (17 files, mostly 21776's). Labels: fix error, unblocks title. Fork CI (Socket) green on 170db3b and 74cd08a.
- **AGC sweep on main 63b98e5 + 21776 a18f8b8 + PR 8 + nested-join:** 2,403 tests, 14 failed, all on main too (7 known + 5 address_draw_space_reuse* that fail on plain main 63b98e5 with "cannot create a whole-unit shadow", fixed by open PR 28863) or build gaps (relinker, libGuestMemoryFixture.prx, registration_prepare_budget exe), which pass once built. No regression.
- **#28866 branch updated:** topic/shader-lane-table-observed-loads 907e602e9c5 -> 170db3b9d2e (merge of 21776 a18f8b8, fast-forward). Checked first on main 63b98e5: 28515 capture prepares (1,834,616), WDL still fails (expected), cache/memory tests pass, waterfall test passes at 8/16 lanes with validation, 0 VUID; check_conventions on branch and on title+body pass. PR head confirmed 170db3b9d2e.
- **Nested-join pushed:** topic/shader-lane-table-nested-join (769d54fc6e7, 74cd08ad5d3 on 170db3b9d2e); merged with main its tree equals the swept tree. Fork draft PR 9 (base = the 28866 branch, 2 commits), subscribed. Page ticket: Discussion 21176 follow-up for Pinos4uro (data/28515-waterfall-lane-tables/wdl-followup-21176.txt).
- **PR #28866 opened by Stan (4 Dec ~12:35 UTC):** the 28515 fix, head 907e602e9c5 (= fork branch), body identical to the page text (3,248 chars; Depends on #21776, Fixes #28515, Unblocks PPSA01859 #9093). subscribe_pr_activity is refused for upstream repos here; check by hand. Next: push the a18f8b8 merge once verified; after merge: reopen 28235, open roundedShift.
- **Swap (Stan agreed, 4 Dec):** Stan closed 28235 at 10:09:58 UTC (with a comment; 3 comments now). 0 open PRs. The 28515 PR goes up from the pushed branch 907e602e9c5 (tested; merges clean with main 63b98e5 and 21776 a18f8b8); the merge with 21776 a18f8b8 (local prep/28515-on-21776-a18f8b8, 170db3b9d2e) is pushed to it only after the checks pass. Reopen 28235 after the 28515 PR merges.
- **21776 on 4 Dec:** relativespace2K merged main (head a18f8b8, no new code, FormatVersion 100), "needs rebase" removed, ran ligmaSec's cache + memory tests (8/8, RX 6800 XT, issuecomment-7398975888); MarcZX10 approved a18f8b8; B-Howell: passes, control fails. Our own run of those tests on the merged head also passes (lavapipe), so no comment is needed. 21776 still lists "Unblocks: PPSA01487"; WDL's e001c80100 only prepares with our nested-join commits.
- **Posted-comment audit (4 Dec):** all links resolve; claims hold (28761 re-run today; no Mesa change to lp_bld_passmgr.c / lp_cs_tpool.c since 2 Dec, control query fine; PR 5 still carries the 0x1ac4 note promised in comment 11). Superseded status lines only: 17 (title not run -> eudaryon ran it), 19 (WDL fails -> nested-join branch).
- **Upstream main 63b98e5** (573 commits past 5ff6ec4): fork main fast-forwarded; all fork branches merge clean; main touched files of fork PR 3 (tests/Graphics.cpp), PR 4 (ShaderResources.cpp), PR 6 (docs) -> re-run 3/4 tests. 34 PRs opened 4 Dec: none overlap our files.
- **Nested-join (Watch Dogs) on main 63b98e5 + 21776 a18f8b8 + PR 8 + 2 new commits:** WDL e001c80100 prepares (3,874,847 words), 28515 unchanged (1,834,616); waterfall test passes at 8/16 lanes, 0 VUID; cache/memory tests pass. Branch topic/shader-lane-table-nested-join (local, 5f5098bf7d5 + 510bc83ad36). Full ^agc_ sweep running.
- **Threads re-read 4 Dec ~00:30 UTC (task: replies to Stan).** 28515: oneandonlydean (issuecomment-7395674476): "by the limit you describe, those two would have to go one after the other. I would open this one first: it gets a title in game, while the lavapipe failure from #28761 is not failing CI yet." So: the 28515 PR first, then roundedShift. Note: after 28235 merges the limit is 20, so both can open the same day. 28476: oneandonlydean asked the author for a memory rule on NVIDIA only and the 8192 KiB byte rule elsewhere (disagrees with Stan's "no constant fits RADV" recommendation, not with his numbers); nothing to Stan. 28469, 22944, 13538 (last: Tamalero 7370253450, a report, no question), 21176, 21776, 28761, 28235: nothing addressed to Stan, nothing disputing his numbers. 22944's page tail (~4.5k chars) was not readable.
- **28761 claims re-run on main 5ff6ec43658:** all six tests pass on 25.2.8 and fail on 26.2.6 and Mesa main; with PR 7, d16 passes on all three and the five f64 still fail on 26.x. Layer loaded, 0 VUID.
- **Measured heads:** 28469 and 28476 have no commits since Stan's numbers; 22944 gained 6c246d9, 2e167bf, d6eaec1 (tests and page-alias fixes; shader diff is a bound fix and one moved call), so the RADV comment's conclusion still applies.
- **Fork main** fast-forwarded c1601e56d53 -> 5ff6ec43658 by plain git push (the API ref PATCH is refused by the proxy).
- **Scheduled wake-ups:** the last remaining self-check (23:50 UTC) also failed ACCESS_DENIED; disabled. Session wake-ups do not work.

## 2026-12-03
- **28235 is in the normal backlog, not stuck (corrected 4 Dec 00:40 UTC).** Earlier I read its absence from the review queue as a blocker. Wrong: all 30 queued PRs carry `unblocks title` (ranked first; 57 more such PRs wait outside the queue), and most merges skip the queue anyway (76 of the last 100 merged PRs had no `unblocks title`). Of 133 PRs opened 29 Nov, 20 are merged and 102 still open. All 118 merges since 1 Dec were by oneandonlydean. Its Build/Emscripten runs do say "Action required" (true but not shown to matter). The CI-approval ask (COMMENTS #23) is withdrawn.
- **Open-PR limit, exact rule (CONTRIBUTING):** 1 open PR with none merged, 20 with at least one; an over-limit PR is closed automatically, reopen it once another is merged *or closed*.
- **APS5_DUMP_SHADERS on v0.1.6:** only "1" or a hex address list; "failed" is parsed as a bad list and dumps every shader. A specific address works on v0.1.6 and main.
- **21776 merged onto main c4c9b3d (FormatVersion 100), and with PR 8 on top:** agc_shader_disk_cache (3 tests) and agc_shader_memory (2) pass, same as main c4c9b3d alone (5/5). These tests create no Vulkan instance, so the validation layer does not apply to them; agc_driver_waterfall_images (the only Vulkan one) skips on the 8-lane host. Captures: PPSA01859 prepares (1,834,616 words) only with PR 8; Watch Dogs fails on all three. No comment drafted: the real merged head does not exist until 21776 is rebased; re-run on it then.
- **#28515 solved on PPSA01859:** eudaryon got in-game frames on the lane-table branch; oneandonlydean asked for a PR (blocked by the one-open-PR limit until 28235 merges). Page tickets 1 (reply) and 2 (PR body) added.
- **Page slip:** version 41 shipped the two new tickets with the link and the text swapped (positional arguments). Version 42 builds them with named fields, asserts the text box is not a URL, and copytest passes on all four boxes.
- **Capture survey (12 issues that mention agc_shader_replay or .prepare.req):** only 24212 (Madden NFL 27) has captures attached directly: 462 .prepare.req files (Nov 20) and two hang captures (Nov 23) whose hanging programs aren't included. The others hold theirs on fork releases/branches (23642, 26267), inline (7459 synthetic, 28306), or not at all. 24212's Nov 20 stop is "guest texture descriptor uses corner sampling which is not implemented". The decode is right: Mesa gfx10-rsrc.json puts SQ_IMG_RSRC_WORD5 CORNER_SAMPLES at bit 23 (gfx10 and gfx10.3). Nobody upstream works on it. Parked: exact emulation (texel mapping per mip, LOD selection) can't be checked without hardware, and the title's main blocker is a TDR hang.
- **texture_sparse_levels on lavapipe 26.x is a test/device-shape mismatch, not a lavapipe bug.** Lavapipe 26.x has one queue family with one queue (graphics|compute|transfer|sparse). AnyPS5 binds sparse texture levels only on a separate sparse queue, or on the main queue when the caller already holds GpuMutex (SparseLevelsSupported, Texture.cpp; deliberate, likely lock order). The test creates textures without the mutex, so they stay dense (2,796,160 bytes at MIN_LOD 2 instead of about 448 KiB) and the test fails. Production on such devices never uses sparse levels either (the draw finisher must not hold GpuMutex): only memory is lost, not correctness. Test fix options: skip with "skipped, the device has no separate sparse binding queue ..." (check_skips accepts "the device has no"), or hold GpuMutex around creation to exercise the main-queue path. Low game impact; joins the newer-lavapipe set (28761). 15817 (Intel Arrow Lake) lists a "T# MIN_LOD" test among four failures: possibly the same shape, unchecked.
- **28761: the maintainer asked for the small roundedShift PR** (oneandonlydean, after Stan posted COMMENTS 15), with a short comment at the line. The five f64 tests stay in the issue. Branch fix/agc-depth-convert-sticky-bit is local, on main d36a492374d: the shift plus a debt fragment. The Conventions check accepts a code comment only with a debt change, and CONVENTIONS says debt comments are written by a human, so Stan writes the comment line. d16 on main fails on 26.2.6 and Mesa main, and passes with the change on all three; validation is clean. None of the 2,274 open PRs (heads fetched) changes DepthConvert.comp.
- **Mesa fix candidate works** (data/lavapipe-daz-miscompile/): dynamic denormal-fp-math in lp_passmgr_run fixes both the compute and the fragment reproducer and AnyPS5 main's d16 test; 31/31 meson tests pass; a full ^agc_ A/B sweep shows no regression (only load flakes, which pass solo) and the same speed. Fragment shaders are wrong even on 25.2.8, because the fold needs LLVM 19+ and render threads have always run with DAZ.
- **Prototype for 28761 done and verified, not pushed** (pr/agc-denorm-flush-probe.md). It contains the D16 sticky-bit fix, a test-side f64 flush probe, and skips limited to denormal results on flushing devices. All 7 tests pass on 25.2.8, 26.2.6 and Mesa main; check_skips, the validation layer and mutation checks are clean. The CI skip checker rejected div_scale's existing summary line, now fixed. Waiting for 28761 replies and Stan's OK before pushing a fork branch.
- **d16_depth_copy on lavapipe 26.1+ is a Mesa miscompile, not allowed flushing** (data/lavapipe-daz-miscompile/). gallivm's blendv.ps register stores make an integer a float bitcast. LLVM (no denormal-fp-math attribute, so IEEE assumed) folds `(x & 0x7fffffff) != 0` to `fcmp une x, 0.0`, and DAZ then reads denormal-looking words as zero. Proven with a standalone 40-line shader: wrong on 26.2.6, right on 25.2.8 and on 26.2.6 with the attribute added. The other five tests still fail with the attribute, so they are real flushing. Mesa main has no fix and no report. The AnyPS5 workaround `(low << 1u) != 0u` is in the prototype worktree. #28761's "the spec allows this" is wrong for d16: correction to draft.
- **Newer lavapipe breaks six AGC tests** (data/lavapipe-mesa261-f64-denormals-2026-12-03.txt). Mesa 76cdbcb9 (Apr 2026, 26.1 and later) sets FTZ/DAZ for compute; causation proven by disabling it. CI isn't affected today. Issue drafted (COMMENTS.md #14). Also built lavapipe from Mesa main with !45313 and !45970 (scratchpad build-lvp, ICD lvp_main_icd.json) for the homebrew runs.
- **Homebrew in the cloud: assessed.** It would help, with real shareable GPU programs. Running is possible here (Xvfb plus lavapipe), but getting the apps is blocked: GitHub release downloads return 403, and building from source means cross-building their Mesa stacks. 11301 (12 Mesa-bundling homebrew abort on Linux) is two lavapipe bugs (Mesa !45313 and !45970, both open), not AnyPS5's. Our parked lavapipe candidate is Mesa 16728, already filed.
- **28461 (GT7 garage deadlock: GpuMutex then allocations vs allocations then GpuMutex) is already fixed:** 28465 (oneandonlydean) merged 2 Dec 21:05; the issue waits for the reporter's retest. Nothing for us.
- **Why merges slowed:** Linux CI tests didn't run on main from 27 Nov to 2 Dec (28555, fixed by 28615), and since 1 Dec almost every merge comes from one collaborator (oneandonlydean). It's maintainer bandwidth, not a code fix.
- **27015 (Super Meat Boy 3D) closed as not worth pursuing:** the NaN repair is about 7% of the module (the reporter's own correction); the bulk is exact f16-in-f32 FMA emulation on a GPU without VK_KHR_shader_fma. Checked overlap first: no f16 NaN payload work or FAST_F16 exists, and APS5_NAN_SPECULATION already covers packed f16.
- **Upstream merges slowed:** 108, 71 and 61 a day (28-30 Nov), then 9 (1 Dec) and 6 (2 Dec). No announcement found. 28235: no review request; the review queue is automatic (TODO Watch).
- **PR 6 description:** added the GTX 1050 inline-mode result (24/24, 0 VUID; only 1 of the 6 runs a shader on the GPU) and Tamalero's October result that the fully inlined real 0x1ac4 program is about 29M words and ran out of memory (25.2.8, before !46213).
- **Post-inline runaway not reproduced synthetically** (bench README, mesa/gen4.py). With the reorder: up to 2,010 value-returning calls, 200 levels of nesting, an enclosing loop and 16 Private globals stored in every diamond stay linear (about 1 to 1.5 walk steps per lookup; 1.36 s and 219 MiB at most). Waiting for Tamalero's trace on the real program.
- **New issues since 2 Dec:** 7, mostly native multisample depth (single title or edge case). Nothing outranks the current items.

## 2026-12-02
- **Daily AGC sweep, lavapipe, main b396d834cb0** (`ctest -R '^agc_' -j4`, 2,340 tests, 182 s): 7 failures, all on STATE.md's known list (depth_fewer_samples, flat_aperture_lds_bounds, gcn_multisample_color_fill, image_d16_load, image_filter_mode_three, upload_cache_read_only_flush, write_back_guest_newer). The flaky draw_recipe_data and dumped_constant_capture passed. Nothing new.
- **13538 thread (via Stan's PDF):** Tamalero ran the reorder on the real 0x1ac4 program: it passes copy_prop_vars, but the growth moves into the post-inline nir_lower_vars_to_ssa (phi builder). dantdmdarealguy: PR 5 changes the real modules about 5%, within noise (6 store sites). Traced which variables are left: return_tmp from nir_inline_functions, plus Private globals (bench mesa/lvssa-trace-main.patch). Not reproduced on synthetic modules (about 3 walk steps per lookup). Stan posted the reply (22:28 UTC). PR 5 description updated.
- **PR 28469 covers table-image writes:** 28 stores go from 3.28M to 84k words; RADV 2.5-3.2x faster. Stan posted it (~13:46 UTC).
- **28515:** the reporter captured shader_217207ec00_failed.req but attached no file; Stan asked for the attachment (22:34 UTC).
- **Survey and impact ranking** (SURVEY.md): 292 open issues. Impact = issues one fix resolves. Waterfall per-lane T# picked; f16 NaN size parked.
- **W2:** 21776 already has 0-VUID runs on six 32-lane GPUs, so the GTX 1050 run was cancelled. PPSA01859 (28515) still aborts with 21776 merged locally; the collaborator says it is not covered. Drafted COMMENTS.md #9, asking for the failing .req (`APS5_DUMP_SHADERS=failed`); page republished (v15).
- Corrections: 21776 is not merged upstream (the reporter merged it locally); 6488 is abandoned.

## 2026-12-01
- **GTX 1050, fork PR 6 (`APS5_SPIRV_OPT=inline`)** (data/gtx1050-pr6-2026-12-01.txt): build with `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, 640f5e12619 on main 18913472847. Main 18/18 pass, PR 24/24 pass, 0 VUID- in both. The 18 shared tests match, and all 6 `*_inline` tests pass. Only `agc_driver_constant_store_inline` runs on the GPU (readback passed); the other 5 are CPU-side. Correctness only. The default build has SPIR-V Tools off, so its earlier 12/16 runs don't count.
- **GTX 1050 flake sweeps** (data/gtx1050-flake-sweeps-2026-12-01.txt): 6 more ^agc_ sweeps on main 483b81fb5a4, each 2,357/0/43 with 0 VUID-. depth_plane_sampling_per_use: 1 of 8 parallel sweeps overall, 0 of 41 solo. Dropped unless it recurs. An NVIDIA sweep of 18913472847 was proposed and declined: its 13 commits touch no AGC code.
- **GTX 1050 follow-ups (local session).** Data: data/gtx1050-flake-sweeps-2026-12-01.txt.
  - The `agc_driver_bda_device` logs show the GTX 1050 selected, no "CPU Vulkan device ... not tested" line, and "Vulkan BDA allocation and execution tests passed", on both main and PR 5. So the multi-dword BDA writes ran on NVIDIA.
  - Six more `^agc_` sweeps on main 483b81fb5a4 (4 at -j6, 2 at -j12, with validation): all 2,357/0/43, with no VUID- lines. `agc_driver_depth_plane_sampling_per_use` stays at 1 failure in 8 parallel sweeps and 0 in 41 solo runs. Not reproduced, so not reported.
  - Windows scripts saved in setup/windows-scripts/. setup/windows.md now records what this PC needed.
- **18:44 check-in.** #28235 unchanged (head dc4894d199, updated Nov 29). #13538 at 31 comments, no reply to Stan. Mesa 16737 still at 3 notes; no related open MR. All four topic branches merge clean. Fork main synced to 18913472847 (13 commits: CLZERO, relinker, Windows write-watch change plus its revert; nothing touching our branches).
- **Flake `agc_driver_depth_plane_sampling_per_use` on lavapipe:** 20/20 solo and 20/20 with 6 busy loops on 4 cores (existing `build`, not rebuilt). It fails at the proof after `DrawDepth` releases the GPU mutex (DepthPlaneSampling.cpp, "table over the bound"). Not reproduced on Linux; the GTX 1050 repeat sweeps decide whether it is real. Untested idea: Windows write-watch noise.
- **PR 5 description:** the GTX 1050 run of `agc_driver_bda_device` also executed the BDA read and multi-dword write cases that lavapipe skips (no "CPU Vulkan device" line; "execution tests passed"), on main and with PR 5. Added.
- **Fork PR 3, 4 and 5 descriptions updated** (18:07 UTC) with the GTX 1050 ctest results: a short NVIDIA bullet under Tested, and the GPU named in the GPUs tested line. Each says that the commit was applied onto main 483b81fb5a4 and that the branch head was not built. PR 5's "Not tested" now says only the NVIDIA ctest run executed on a GPU. No new `#N` refs.
- **GTX 1050 AGC ctest, run on Stan's PC by the local session.** Main 483b81fb5a4; driver 582.67; Vulkan 1.4.312; validation layer 1.4.363. Data: data/gtx1050-agc-main-2026-12-01.txt and data/gtx1050-fork-prs-2026-12-01.txt.
  - `^agc_` (2,400 tests): 2,356 pass, 1 fail, 43 skip with validation; 2,357 pass, 0 fail, 43 skip without. No VUID- lines in either run. The layer was inserted in 1,716 test logs.
  - All 9 tests on STATE.md's known-failing list pass on NVIDIA, so those failures are lavapipe-only.
  - New flake, load only: `agc_driver_depth_plane_sampling_per_use` ("took the full walk instead of the fast proof"). It failed in 1 of 2 parallel sweeps and 0 of 41 solo runs. Not filed.
  - Fork PRs 3, 4 and 5, each applied onto main with cherry-pick -n: each matches main on its focused and wider test sets, with no VUID- lines.
    - PR 5: 270/0/3 of 273.
    - PR 3: 27/27.
    - PR 4: 60/0/1 of 61; main has 59/0/1 of 60. The extra test is PR 4's new one.
  - Build times (-j8, Ryzen 5 3600, 16 GB): clone 23 min; configure 2.5 min; first build 55 min; rebuild after a PR swap 2 to 15 min.
- **GTX 1050 runs 1 and 2** (driver 582.67). PR #5 is 2.7x, 4.1x and 6.6x faster at 4, 8 and 16 callees; pre-inlining is 30–43x slower; the DontUnroll note loop has no effect. Stan's local PC session is setting up the AnyPS5 toolchain (WinLibs 15.2.0 r7, Vulkan SDK 1.4.363.1, Defender exclusion; Smart App Control was already off).
- **AnyPS5-side workaround measured.**
  - Pre-inlining the helpers (clear DontInline, merge-return, inline-exhaustive) makes RADV skip the first copy_prop_vars: 16 callees, Mesa main 3,108 to 2,619 MiB; 25.2.8 5,402 to 4,660 MiB. lavapipe hashes are identical.
  - `APS5_SPIRV_OPT=full` does not help: SPIRV-Tools respects DontInline, leaving 661 of 804 calls (+1,344 MiB).
  - AnyPS5's `InlineFunctions()` only flips the DontInline hint (used for NVIDIA mesh shaders).
  - Release builds have no SPIRV-Tools.
  - Drafted follow-up comment #5. No PR: maintainers' call, and the queue is blocked.
- **Mesa 16737 (Tamalero, Oct 31)** already diagnoses copy_prop_vars. Today hakzsam asked for a re-test of main since !46213.
  - Re-tested Tamalero's nested-400x160 files on main 2f052e90: 1 call takes 1,776 MiB and 22.1 s, against 949 MiB and 6.7 s with 0 calls.
  - With SSA before inlining: 949 MiB and 6.6 s. The one-line reorder makes the 1-call case cost the same as the 0-call case.
- **Mesa policy:** no AI-written comments, MRs or code comments, so the Mesa reply is facts-only for Stan to write. Removed the code comment from the patch.
- **Comment queue page** published: https://claude.ai/artifact/5dwtgX2ohM9439ZDDNMJ9y
- **My fork commits that named #13538 show on the upstream issue.** Stopped doing that.
- **copy_prop_vars, the real OOM stage.** Instrumented Mesa. The first call after inlining is quadratic: if/loop clones x the vtn temps inlined into the caller.
  - Lowering helpers to SSA before inlining (RADV, one line) cuts that call's memory 18x on Mesa main (16 callees: +1,271 to +69 MiB) and 10x on 25.2.8.
  - Validation build OK. lavapipe with the same reorder gives identical hashes and ctest results.
  - Patches and tools are on bench/compute-shader-cost under mesa/.
  - The nesting hypothesis (compare chain) was tested and withdrawn.
- **Built Mesa main** (2f052e90) with libdrm 2.4.133 in a private prefix, and lavapipe 25.2.8 with llvm-20-dev.
- **Daily AGC sweep on main 483b81fb5a4** (lavapipe, `ctest -R '^agc_' -j6`, 2,338 tests, twice).
  - All failures are known: depth_fewer_samples, flat_aperture_lds_bounds, gcn_multisample_color_fill, image_d16_load, image_filter_mode_three, upload_cache_read_only_flush, write_back_guest_newer, and draw_recipe_data (1 of 2 runs).
  - New flake: `agc_driver_dumped_constant_capture` failed once (1 of 2 sweeps; 0 of 60 solo runs, idle or under CPU load). It failed on the `known.served` counter check ("waited for the GPU instead of reading the dumped words"), not on data. No issue or PR names it. Upstream CI now retries a failed test once (#28454). Not worth a report unless it recurs.
- **06:44 check-in.** #28235 unchanged. Branches merge clean. Fork main synced (483b81fb5a4). #22944's new head 6c246d9 changes only two tests, so our ac8141c numbers stand.
- **RADV, PR #5 plus DontUnroll on the note loop.** 8_8_1: 820 to 551 MiB; 16_8_1: 3,349 to 2,113 MiB. lavapipe hashes are identical at 1_8_1, 2_8_2 and 4_8_1. u_page 16_8_1: 5,334 MiB against 5,402 (−1%).
- **#13538 thread.** The real OOM is in copy_prop_vars, before unrolling; hugodearaujo's one-pass-loop DontUnroll cut time but not peak. Our win applies after that stage. `note_bda_write` has been upstream since Oct 10.
- **Windows build of `pipeline_cost`** (MinGW, imports only vulkan-1.dll). It adds a nonce OpSourceExtension so that driver caches miss (validated on lavapipe). Kit for Stan's GTX 1050: main / pr5 / u_note / p22944.
- **Made this branch** (`notes/claude-context`), at Stan's request.
- **Live check of upstream:**
  - #28235: still waiting on a maintainer.
  - #22944: new head 6c246d9; Stan's RADV comment is up.
  - #28200: closed, fixed by #28163.
  - #13538: gccody reports that the RTX 3080 stalls too.
- **Per-loop DontUnroll, RADV navi21.** Rows are 8_8_1 unless named.

  | Variant | Time | Peak RSS |
  |---|---|---|
  | `main` | 26.8 s | 1,250.5 MiB |
  | u_note (`note_bda_write` probe loop only) | 14.6 s | 748.6 MiB |
  | `main` 16_8_1 | 97.5 s | 5,402 MiB |
  | u_note 16_8_1 | 57.4 s | 2,882 MiB |
  | u_search 8_8_1 | 24.7 s | 1,250.8 MiB (no change) |

  u_note gives almost all of V2's gain (762 and 2,733 MiB with all four loops), and lavapipe passes with it. Why: the loop is bounded by the constant `WrittenPageProbes` (8), so NIR unrolls its 4 atomics and nested ifs 8 times at every note site.
  - `main`'s peak RSS was 1,294.7 MiB in earlier runs, so peak RSS is not exactly repeatable: it moves by about 3%.

## 2026-11-30
- **Fork PR #5** (one write lookup per 32-bit store): measured on RADV. 16_8_1 went from 5,446 to 3,391 MiB.
- **Tools** pushed to `bench/compute-shader-cost`.
- **#22944 + #5** measured together. They add up (2,057 MiB), with matching hashes.
- **V1 and V2** (DontUnroll on the outer loop, or on all four loops): big RADV gains, but they crash lavapipe. The root cause is Mesa's unmasked uniform global load.

## 2026-11-29
- **Fork #2 closed:** #28316 duplicates it.
- **Fork #3 and #4** made as drafts, queued behind #28235.
- **#28200:** answered.
