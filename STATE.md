# State (checked 2026-12-05 ~12:30 UTC)

Treat every line as a dated snapshot; re-check live before acting. Results and history: LOG.md, data/audit-2026-12-04.txt, data/ci-2608/evidence.txt.

## Upstream (boykopovar/AnyPS5), main 18c21ba60f8 (full audit 6 Dec: combined tree on d8307ba, 2486/2486 SPIRV-Tools OFF, 2498/2498 ON)
- **Merging:** oneandonlydean does all merges. Open-PR limit (CONTRIBUTING): 1 open PR with none merged, 20 with at least one; an over-limit PR is closed automatically, reopen it once another is merged or closed.
- **CI Linux runner:** anyps5-3-linux-6, llvmpipe Mesa 26.0.8 / LLVM 21.1.8 (Plyxen, run 47347419084). Linux tests run on pushes to main and dispatched batch builds, not on PR events.
- **#28866** (Stan's 28515 PR, head 9dbc3bdce0a = 21776 9c88547 (FormatVersion 101) + two commits, pushed 6 Dec): open; labels fix error, unblocks title. MarcZX10 nothing required; JJenkx Windows 50/50 x3; ycbuzi whole ctest on Windows Server 2022/2025 (no GPU tests); CodeRabbit Minor (21776's span, answered on 21776). Re-verified 5 Dec on main 1f5c14c: both captures prepare, 208/208 related tests, waterfall 8/16 lanes 0 VUID. Waits on #21776. Its Build run (47316015442) awaits maintainer approval (first-time contributor), which keeps it out of the review queue.
- **#21776** (relativespace2K): head 9c88547 (FormatVersion 101, 5 Dec; #28866 already on it). Plyxen re-approved 9c88547 (6 Dec, 6210573147); approved by MarcZX10 and Plyxen, `needs rebase` removed 4 Dec, merges clean with main. Stan posted the span-bound fix (issuecomment-7424313447, fork PR 10); relativespace2K replied 6 Dec (7462947881): follow-up PR by him after merge. Fork PR 10's commit cherry-picks onto 9c88547 (same tree as a merge): 209/209, red arm fails without the fix (6 Dec).
- **#28235**: closed 4 Dec by Stan for the slot; reopen after #28866 merges, then open the roundedShift PR (page Waiting ticket; branch still merges clean, DepthConvert.comp untouched on main; re-check open PRs and tests that day).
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

## Next (replaces TODO.md since 5 Dec; re-rank when an item finishes)

**17 Dec reset (Stan: do large-scale work, stop just re-checking quiet threads).** Active work, in order:
1. **RE4/RE2 shape (#7345):** pixel shader, T# loaded per lane by buffer_load_dwordx4 at an offset from GetInterpolationParameter, made uniform by a ReadFirstLane waterfall. #21776's TryMakeLaneTableColumn needs idxen loads, a U32 key and an 8-dword handle. Probe (scratchpad re4/probe.cpp.inc): compute control vs pixel wave32/wave64 vs offen loads, through GetResourcePlan on #28866's branch. Then: extend the matcher if it rejects, with tests (compile + lavapipe execution).
2. Full ^agc_ sweep of today's main on Mesa 26.0.8 and 26.2.6 (CI avx) for unfiled failures (running).
3. Survey refreshed 17 Dec: 203 open issues (292 on 2 Dec); 34 new since 2 Dec; new ones in our area already have PRs (31028->31045, 30841->30992, 30953->30989).
4. Later: #13538 giant-shader NIR memory at the source; #27015 f16 NaN repair size.
How items are chosen: impact = open issues one fix resolves (a title that stops > wrong output > slow; all GPUs > one vendor); check what others are doing first; evidence before claims (name commits, main vs change, say where measured); Stan has the final say on anything posted upstream.
1. **#28866 to merge:** done 6 Dec: branch on 21776 9c88547, verified, pushed. New Build run 47628317149 awaits approval; Conventions startup failure is repo-wide. Next: watch for approval/merge of #21776, then #28866.
2. **After #28866 merges:** reopen #28235; open the roundedShift PR (page Waiting ticket; re-check open PRs on DepthConvert.comp and the d16 tests that day); then fork PR 9 (Watch Dogs nested join) as a follow-up, unless Pinos4uro reports first.
3. **Reactive:** replies from peacocksir (#28316 skip lines), JJenkx (#28861), relativespace2K (#21776 span fix, fork PR 10), Plyxen (#28761), Pinos4uro (WDL), Tamalero (#13538), oneandonlydean (#28866 CI).
4. **#28761's five f64 tests:** maxcurzi opened #29202 (5 Dec) with the same probe-and-skip design. Help it land: independent lavapipe runs (25.2.8, 26.0.8, 26.2.6, Mesa main), red arm, MarcZX10's div_scale note.
5. **Giant compute shaders (~8 issues: 12089, 6118, 25019/24525, 13538...):** watch 28469 for a Mafia replay; PR 5 goes after #22944 (Stan, 6 Dec); stacked branch ready.
6. **Parked:** CPU submission cost (crowded); f16 NaN repair (not worth it); note-loop DontUnroll (22944 removes the loop).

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
| 9 | topic/shader-lane-table-nested-join (8c744e8bd35, on #28866 5116eeb; diff vs it = 2 files) | Watch Dogs e001c80100 (nested join), based on #28866's branch; follow-up PR after #28866, or folded in if maintainers prefer |
| 11 | fix/agc-flat-lds-bounds-run-on-lavapipe (6168d84a30b, on main 46ee784) | drop the 4-line skip in FlatApertureLdsBounds.cpp (left after #28316 merged). Passes 3/3 on lavapipe 25.2.8/26.0.8/26.2.6/main with VVL, 0 VUID; with #28316's fix reverted it fails. Open as PR when the 1-open-PR limit allows (after #28866). |
| 10 | topic/lane-table-span-bound (ef185a790d5, base base/pr21776-a18f8b8) | relativespace2K (6 Dec, 7462947881): agrees, not in #21776; he will open a follow-up with the reach bound + verifyLaneImageTable check after #21776 merges. Keep the branch; cherry-picks clean onto 9c88547 |
| 8 | topic/shader-lane-table-observed-loads (5116eeb64e6, Dean merged main twice on 10 Dec) | = upstream PR #28866; don't push over a maintainer's head |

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
