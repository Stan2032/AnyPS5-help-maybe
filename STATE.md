# State (checked 2026-12-05 ~12:30 UTC)

Treat every line as a dated snapshot; re-check live before acting. Results and history: LOG.md, data/audit-2026-12-04.txt, data/ci-2608/evidence.txt.

## Upstream (boykopovar/AnyPS5), main 6b5acfc1cb6 (our latest full re-verify: 1f5c14c, 5 Dec)
- **Merging:** oneandonlydean does all merges. Open-PR limit (CONTRIBUTING): 1 open PR with none merged, 20 with at least one; an over-limit PR is closed automatically, reopen it once another is merged or closed.
- **CI Linux runner:** anyps5-3-linux-6, llvmpipe Mesa 26.0.8 / LLVM 21.1.8 (Plyxen, run 47347419084). Linux tests run on pushes to main and dispatched batch builds, not on PR events.
- **#28866** (Stan's 28515 PR, head 170db3b9d2e = 21776 a18f8b8 + two commits): open; labels fix error, unblocks title. MarcZX10 nothing required; JJenkx Windows 50/50 x3; ycbuzi whole ctest on Windows Server 2022/2025 (no GPU tests); CodeRabbit Minor (21776's span, answered on 21776). Re-verified 5 Dec on main 1f5c14c: both captures prepare, 208/208 related tests, waterfall 8/16 lanes 0 VUID. Waits on #21776. Its Build run (47316015442) awaits maintainer approval (first-time contributor), which keeps it out of the review queue.
- **#21776** (relativespace2K): head a18f8b8; Plyxen (5 Dec review): FormatVersion 100 now collides with main's 100 (#23243), bump to 101 needed; when it lands, merge its head into #28866's branch and re-verify. approved by MarcZX10 and Plyxen, `needs rebase` removed 4 Dec, merges clean with main. Stan posted the span-bound fix (issuecomment-7424313447, fork PR 10); no reply yet.
- **#28235**: closed 4 Dec by Stan for the slot; reopen after #28866 merges, then open the roundedShift PR (page Waiting ticket; branch still merges clean, DepthConvert.comp untouched on main; re-check open PRs and tests that day).
- **#28861** (JJenkx, BDA lookup exit loop DontUnroll, head 50f742d; approved by MarcZX10 and Plyxen): segfaults agc_driver_flat_apertures_2..5 on lavapipe 25.2.8 and 26.0.8 (CI's), passes on 26.2.6. Mesa fix 63b89856 (!42620), in 26.2.6, not in 26.0.8/26.1.8. Stan posted 3 comments (7424307733, 7424884361, 7426436620); no reply yet.
- **#28967** (oneandonlydean): merged 5 Dec (35c5175) with five lavapipe skips/tolerances, incl. flat_aperture_lds_bounds skip at subgroup < 32. Stan's objection (7424893587) unanswered; peacocksir agreed (7428858318).
- **#28316** (peacocksir, flat LDS ordering, head 4051d66, approved by MarcZX10): fixes flat_aperture_lds_bounds on lavapipe; after #28967 the test is skipped unless #28316 drops the 4 lines. Stan asked (7437349890).
- **#28761** (Stan's issue): six f64/d16 tests fail on lavapipe from Mesa 26.1; CI on 26.0.8 not affected yet. Plyxen's 13 runner failures are other, older lavapipe failures (Stan replied 7424876182).
- **Pending replies:** Pinos4uro (21176, WDL on nested-join branch), Tamalero (13538, nir-pass-rss), medazizmakni2010-ctrl (7345, shader file), plus the four above.
- **#28913** (brajankw umbrella): watch "admit concurrent long pipeline builds within a byte budget" and "resolve sampler indices through waterfall control flow".
- **#28515** (PPSA01859): eudaryon in-game frames on our branch; fix is #28866.
- **Competing PRs for the 28515 shader** (replayed on 5ff6ec4): #28773, #28242 still fail; #6488, #10193 stale. Only #21776 + our two commits prepare it.
- **#28476**: oneandonlydean asked the author for an NVIDIA-only memory rule. **#22944**: head d6eaec1 (unchanged since 1 Dec).
- **#13538**: Stan posted NIR vs ACO memory + nir-pass-rss patch (7416017778); waiting on Tamalero.

## Fork (Stan2032/AnyPS5-help-maybe). Fork main = upstream 1f5c14c17ca (synced 5 Dec). All branches merge clean with it.
| # | Branch | Upstream plan |
|---|---|---|
| 1 | ccr-a0f6b9a2-wgezat | Is #28235 |
| 2 | topic/shader-flat-lds-wave-order | Closed, superseded by #28316 |
| 3 | topic/agc-draw-key-point-registers | After #28235 merges |
| 4 | topic/agc-draw-snapshot-epoch-zero | With #3 |
| 5 | topic/shader-bda-store-one-lookup | Stan's call; overlaps #22944 (say which goes first) |
| 6 | topic/shader-spirv-opt-inline | Stan's call, after #5 |
| 7 | fix/agc-depth-convert-sticky-bit (ebc4d36d2a8) | roundedShift PR; page Waiting ticket 2; after the 28515 PR |
| 9 | topic/shader-lane-table-nested-join (490cbb10bd6) | Watch Dogs e001c80100 (nested join), based on #28866's branch; follow-up PR after #28866, or folded in if maintainers prefer |
| 10 | topic/lane-table-span-bound (ef185a790d5, base base/pr21776-a18f8b8) | span-bound fix for 21776; offered on 21776, relativespace2K's call |
| 8 | topic/shader-lane-table-observed-loads (170db3b9d2e) | = upstream PR #28866 (head 170db3b9d2e) |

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
