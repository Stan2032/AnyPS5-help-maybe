# State (checked 2026-12-05 ~12:30 UTC)

Treat every line as a dated snapshot; re-check live before acting. Results and history: LOG.md, data/audit-2026-12-04.txt, data/ci-2608/evidence.txt.

## Upstream (boykopovar/AnyPS5), main 18c21ba60f8 (full audit 6 Dec: combined tree on d8307ba, 2486/2486 SPIRV-Tools OFF, 2498/2498 ON)
- **Merging:** oneandonlydean does all merges. Open-PR limit (CONTRIBUTING): 1 open PR with none merged, 20 with at least one; an over-limit PR is closed automatically, reopen it once another is merged or closed.
- **CI Linux runner:** anyps5-3-linux-6, llvmpipe Mesa 26.0.8 / LLVM 21.1.8 (Plyxen, run 47347419084). Linux tests run on pushes to main and dispatched batch builds, not on PR events.
- **#28866** (Stan's 28515 PR, head 9dbc3bdce0a = 21776 9c88547 (FormatVersion 101) + two commits, pushed 6 Dec): open; labels fix error, unblocks title. MarcZX10 nothing required; JJenkx Windows 50/50 x3; ycbuzi whole ctest on Windows Server 2022/2025 (no GPU tests); CodeRabbit Minor (21776's span, answered on 21776). Re-verified 5 Dec on main 1f5c14c: both captures prepare, 208/208 related tests, waterfall 8/16 lanes 0 VUID. Waits on #21776. Its Build run (47316015442) awaits maintainer approval (first-time contributor), which keeps it out of the review queue.
- **#21776** (relativespace2K): head 9c88547 (FormatVersion 101, 5 Dec; #28866 already on it). Plyxen re-approved 9c88547 (6 Dec, 6210573147); approved by MarcZX10 and Plyxen, `needs rebase` removed 4 Dec, merges clean with main. Stan posted the span-bound fix (issuecomment-7424313447, fork PR 10); relativespace2K replied 6 Dec (7462947881): follow-up PR by him after merge. Fork PR 10's commit cherry-picks onto 9c88547 (same tree as a merge): 209/209, red arm fails without the fix (6 Dec).
- **#28235**: closed 4 Dec by Stan for the slot. DO NOT reopen: brajankw's #29050 (merged 6 Dec) makes the test wait up to 10 s for the release thread. Checked 2 Jan on main d851e6531fd under four busy loops: main 30 of 30 pass, with that wait removed 12 of 30 fail. The roundedShift follow-up merged as #32972.
- **#28861** (JJenkx, BDA lookup exit loop DontUnroll, head 50f742d; approved by MarcZX10 and Plyxen): segfaults agc_driver_flat_apertures_2..5 on lavapipe 25.2.8 and 26.0.8 (CI's), passes on 26.2.6. Mesa fix 63b89856 (!42620), in 26.2.6, not in 26.0.8/26.1.8. Re-verified 6 Dec on main 18c21ba: main passes 2..5 on all three; with #28861 all four crash on 25.2.8/26.0.8, pass on 26.2.6. Stan posted 3 comments (7424307733, 7424884361, 7426436620); no reply yet.
- **#28967** (oneandonlydean): merged 5 Dec (35c5175) with five lavapipe skips/tolerances, incl. flat_aperture_lds_bounds skip at subgroup < 32. Stan's objection (7424893587) unanswered; peacocksir agreed (7428858318).
- **#28316** (peacocksir, flat LDS ordering, head 4051d66, approved by MarcZX10): fixes flat_aperture_lds_bounds on lavapipe; after #28967 the test is skipped unless #28316 drops the 4 lines. Stan asked (7437349890).
- **#28761** (Stan's issue): six f64/d16 tests fail on lavapipe from Mesa 26.1; CI on 26.0.8 not affected yet. Plyxen's 13 runner failures are other, older lavapipe failures (Stan replied 7424876182).
- **Pending replies:** Pinos4uro (21176, WDL on nested-join branch), Tamalero (13538, nir-pass-rss), medazizmakni2010-ctrl (7345, shader file), plus the four above.
- **#28913** (brajankw umbrella): watch "admit concurrent long pipeline builds within a byte budget" and "resolve sampler indices through waterfall control flow".
- **#28515** (PPSA01859): eudaryon in-game frames on our branch; fix is #28866.
- **Competing PRs for the 28515 shader** (replayed on 5ff6ec4): #28773, #28242 still fail; #6488, #10193 stale. Only #21776 + our two commits prepare it.
- **#28476**: oneandonlydean asked the author for an NVIDIA-only memory rule. **#22944**: head 97edeec (6 Dec: 5-line runtime fix in BdaResources.cpp; codegen unchanged since Stan's 30 Nov measurement).
- **#13538**: Stan posted NIR vs ACO memory + nir-pass-rss patch (7416017778); waiting on Tamalero.

## Next (updated 2027-01-02 17:45 UTC; the full list is PLAN.md, made from page/plan.py; gaps in GAPS.md, links in map/CONNECTIONS.md)
Main: e21252e161d (2 Jan 17:36; fork main synced). Stan's open PRs: #35550 (Branches), #35549 (Pointers), #35408, #35407 (draft), #35376 (draft), #35212, #35010, #33977, #28866. Nobody is waiting for a reply from Stan (checked 2 Jan 16:53). Page: nothing to post (all 3 done 17:52).
1. Rounding: #35376, open as a draft (Depends on #35010). Branch fix/shader-table-store-rounding efe50843bed on origin. When #35010 merges: merge main in, test again, Stan presses Ready for review.
2. "Skipped" fix: #35408, open, needs a review. Branch fix/shader-skipped-descriptor-load 80b7b701a44 on origin; text data/skipped-load/pr_body.md.
3. "Pointers" fix: #35549, open, needs a review. Branch fix/shader-split-descriptor-guards bf7349324ee on origin; text data/pointers/pr_body.md.
4. Choice: #35407, open as a draft (Depends on #34602). Branch fix/shader-lane-descriptor-choice a072e4903ac on origin (CodeRabbit's lane-number finding fixed 2 Jan); new text in place since 17:52. When #34602 merges: merge main in, test again, Ready for review.
5. Evergate (descriptor web limits): one commit a3b275f680b, branch fix/shader-descriptor-web-limit (local) on Pointers bf7349324ee. 300 random programs: 3 refused (178 before), 0 wrong; 494 programs identical; safeguards removed one by one. Left: full run (the joined run covers it), agc_shader_memory on all four renderers. Text data/web-limit/pr_body.md. Draft PR only once Pointers is open.
5b. Computed (T# from a buffer read at a computed offset, on a branch): one commit 72fd796ecf9, branch fix/shader-computed-descriptor-offset (local, wbase) on Pointers bf7349324ee. Everything filled in data/computed/pr_body.md but the full run. Draft PR only once Pointers is open. Follow-up idea: samplers read this way (all 116 leftovers).
5c. Registers (called Branches on the page): #35550, open, needs a review. Branch fix/shader-web-check-live-words ce4d8a15fc4 on origin; text data/rawoffset/pr_body.md.
5e. Scaled (table offset already scaled when branches join): one-condition prototype in wbase (uncommitted, on the joined tree), driver copy wv/ms1. Next: clean branch from main, why the original condition was there, refusal tests, random tests.
5d. Joined run: local/joined-0102 c09962ebb76 (all six fixes on main e21252e161d), building in wmain, then `bash $S/wv/full.sh $S/wmain $S/mesa/lvp26.2.6.json full_join_2626` as its own task.
6. #28866: maintainers merge main; hands off. After it: lane masks, PR 9 (Watch Dogs). After #35010: PR 12.

Older plans and states are in LOG.md.

## Ideas (unverified; test before anything is posted)
- **Explicit-LOD gather on any table image (CodeRabbit, 6 Dec) — CHECKED 6 Dec: real but already documented debt** (docs/dev/debt batch-28 entry: tables gather base level; #23666 keeps the gate). Lane-table image_gather4_l compiles to 8 OpImageGather, no Lod, no fetch. No issue needed. Original note: main's LOD-honouring gather path (SpirvImageEmitter ~L2127, #12790) requires `table == NoTable`, so a table-backed image_gather4_l may take plain OpImageGather and lose the LOD. Write a test on main (pointer or selected table + gather4_l at LOD 1, check texels come from mip 1). If it fails, it is a main bug independent of #21776: issue or small PR.
- **Partial-quad implicit samples under lane tables — CHECKED 6 Dec:** ImplicitDerivatives is false outside the pixel stage, so the compute shaders we fix can't hit it; in pixel stage 21776 already gives skipped lanes NullCode. Original note: our proof accepts waterfalls whose skipped lanes never reach the image; in a fragment shader a quad could then sample with only some lanes. Check whether TryMakeLaneTableColumn is reachable for fragment-stage implicit-derivative samples with our change (implicitDerivatives flag), and whether 21776 already refuses that case. If reachable, add a WaterfallImages fragment case. Matters for #28866's soundness claim; the two captures we fix are compute.
- **Other titles with the waterfall shape:** RE4 (#7345) still waits on the reporter's shader; GTA VI (#27758) image deferrals are a different (guarded-offset) shape. Re-scan new issues weekly for ReadLane(SelectU32(...LoadBufferU32x4...)) chains.
- **CI runner Mesa:** when the runner moves to 26.1+, #28761's f64 tests need #29202 (with the check_skips wording fix) and d16 needs the roundedShift PR; #28861 needs Mesa 26.2+ or the loop unrolled on llvmpipe.

## PC session
The Windows GTX 1050 session (session_0125gxvd74UvPFHQeoXg7xKv) has no environment since 3 Dec (deleted), so no PC items. Real-GPU checks now come from other testers' reports on the PRs.

## Fork (Stan2032/AnyPS5-help-maybe). Fork main = upstream 18c21ba60f8 (synced 6 Dec). All branches merge clean with it.
| # | Branch | Upstream plan |
|---|---|---|
| 1 | ccr-a0f6b9a2-wgezat | Is #28235 |
| 2 | topic/shader-flat-lds-wave-order | Closed, superseded by #28316 |
| 3 | topic/agc-draw-key-point-registers | DROP upstream plan: duplicates #19821's 47c61b7 (29 Nov, same registers) |
| 4 | topic/agc-draw-snapshot-epoch-zero | With #3 |
| 5 | topic/shader-bda-store-one-lookup (+ topic/shader-bda-store-one-lookup-on-22944 = 59b1e4759c2 on 22944 97edeec) | Stan decided 6 Dec: #22944 first, then PR 5 from the -on-22944 branch (re-verified 6 Dec: RADV -30-40% time, -18-22% peak on top of 97edeec; same hashes; red arm) |
| 6 | topic/shader-spirv-opt-inline | After #5 (opt-in mode) |
| 7 | fix/agc-depth-convert-sticky-bit (ebc4d36d2a8) | roundedShift PR; page Waiting ticket 2; after the 28515 PR |
| 9 | topic/shader-lane-table-nested-join (d6d371c70ab, on #28866 bbbed53; diff vs it = 2 files) | Watch Dogs e001c80100 (nested join), based on #28866's branch; follow-up PR after #28866, or folded in if maintainers prefer |
| 12 | topic/shader-table-store-shared-texel (7675f2a8cce, on main c75c7a7) | table image_store converts its texel once per format, not per format and shape. 28 stores on RADV: 2.7-3.4 s / 226 MiB -> 0.6-0.8 s / 84 MiB (synthetic). Bytes identical to main. data/12089/. Waits for PR slot |
| 11 | fix/agc-flat-lds-bounds-run-on-lavapipe (6168d84a30b, on main 46ee784) | drop the 4-line skip in FlatApertureLdsBounds.cpp (left after #28316 merged). Passes 3/3 on lavapipe 25.2.8/26.0.8/26.2.6/main with VVL, 0 VUID; with #28316's fix reverted it fails. Open as PR when the 1-open-PR limit allows (after #28866). |
| 10 | topic/lane-table-span-bound (ef185a790d5, base base/pr21776-a18f8b8) | relativespace2K (6 Dec, 7462947881): agrees, not in #21776; he will open a follow-up with the reach bound + verifyLaneImageTable check after #21776 merges. Keep the branch; cherry-picks clean onto 9c88547 |
| 8 | topic/shader-lane-table-observed-loads (bbbed53f324, on #21776 02054a6) | = upstream PR #28866; don't push over a maintainer's head |

Fork PR bodies 3-5 had bare upstream #N, and those did show on upstream pages (#28235 lists fork #2 and #3). Rewritten without # on 4 Dec; upstream-ready originals in data/fork-pr-bodies/. Existing cross-reference events stay.

## Other branches
- `bench/compute-shader-cost`: measurement tools.
- `notes/claude-context`: this branch.

- **CI Linux runner (4 Dec):** anyps5-3-linux-6, llvmpipe Mesa 26.0.8 / LLVM 21.1.8; main's Linux job red since run 47347419084. #28967 (oneandonlydean) skips 5 tests incl. flat_aperture_lds_bounds (we argue #28316 instead).

## Known failing on upstream main (not ours), last full list 2026-12-01 at 483b81fb5a4
- Claimed by open PRs (checked 29 Nov): image_d16_load (#28115), image_filter_mode_three (#27671), gcn_multisample_color_fill (#27800), upload_cache_read_only_flush (#28086), write_back_guest_newer (#28124), flat_aperture_lds_bounds (#28316), draw_recipe_data (flaky; #28235).
- Lavapipe device limit: depth_fewer_samples. Rare flake: dumped_constant_capture. GTX 1050 flake: depth_plane_sampling_per_use (1 of 8 sweeps).
- Lavapipe 26.x only: the six #28761 tests.

## Session limits
- Scheduled wake-ups into this session fail (ACCESS_DENIED) since ~1 Dec; all self-reminders disabled. Fresh-session scheduled task offered to Stan, no answer yet.
- No upstream posting from here (needs push access). Upstream REST and attachments blocked; git fetch, search API and web-fetch work.

## Ready for Stan / open PRs (2 Jan 11:38, 20 allowed): open #28866 (maintainers merge main; hands off), #33977 and #35212 (need title numbers), #35010 (needs a review). Merged: #32972, #33737-#33740, #34931, #35094, #35184. #35408 (Skipped, needs a review). Drafts: #35376 (Rounding, waits for #35010), #35407 (Choice, waits for #34602). PR 6 shelved 31 Dec. Below: older queue text
One open PR allowed until one merges (#28866 is open). Queue, each verified on main and pushed to the fork: 1) PR 5 BDA one write lookup -> topic/shader-bda-store-one-lookup-on-main 1541f0d (#22944 merged 20 Dec); 2) PR 7 roundedShift d16 fix (page ticket p28761); 3) flat-lds skip removal; 4) PR 9 Watch Dogs nested join (after #28866 merges). 5) table image_store shared texel (23 Dec) -> topic/shader-table-store-shared-texel 7675f2a8cce, fork PR 12; conflicts with 19096 if that merges first; not measured on a title.
