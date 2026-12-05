# State (checked 2026-12-04 ~18:45 UTC)

Treat every line as a dated snapshot; re-check live before acting. Results and history: LOG.md, data/audit-2026-12-04.txt.

## Upstream (boykopovar/AnyPS5), main 2c43b61acf0 (our audits ran on 63b98e5bf85)
- **Merging:** oneandonlydean did all 118 merges since 1 Dec. Open-PR limit (CONTRIBUTING): 1 open PR with none merged, 20 with at least one; an over-limit PR is closed automatically, reopen it once another is merged or closed.
- **#28866** (Stan's 28515 PR, opened 4 Dec, head 170db3b9d2e = 21776 a18f8b8 + two commits): open; labels fix error, unblocks title (+ area labels). MarcZX10: nothing required, no findings. JJenkx: Windows/RX 6700 XT 50/50 tests pass 3/3. CodeRabbit: one Minor finding in 21776's lane-keyed path (heap size passed to AGC), no merge blocker. Waits on 21776.
- **#28235**: closed 4 Dec by Stan for the slot; reopen after #28866 merges, then open the roundedShift PR (page Waiting ticket).
- **Pending replies:** Pinos4uro (21176, try WDL on nested-join branch), Tamalero (13538, run nir-pass-rss on 0x1ac4), medazizmakni2010-ctrl (7345, shader file).
- **#28861** (JJenkx, BDA lookup exit loop DontUnroll, head 50f742d; approved by MarcZX10 and Plyxen): on lavapipe Mesa 25.2.8 it makes agc_driver_flat_apertures_2..5 segfault (A/B on main 63b98e5 and 2c43b61); 26.2.6 passes. Its PR run skipped the Linux job. Page ticket c28861 (COMMENTS #27) for Stan.
- **#28913** (brajankw umbrella, ~113 planned PRs for open-world workloads): watch "admit concurrent long pipeline builds within a byte budget" and "resolve sampler indices through waterfall control flow".
- **#28515** (PPSA01859): eudaryon got in-game frames on fork branch topic/shader-lane-table-observed-loads (7393089970). oneandonlydean asked for a PR on top of #21776 (7393674050), then said to open it before the roundedShift PR (7395674476). Stan replied (7395120331). 13 comments.
- **#21776** (relativespace2K, waterfall lane tables): head d5b1ba7 (cache format 100), `needs rebase` (conflicts only in ShaderDiskCache.hpp FormatVersion). ligmaSec asked for shader-memory and cache tests on the merged head; we ran them on a hand-merged head (pass, same as main) and wait for the real rebase.
- **Competing PRs for the 28515 shader** (replayed on 5ff6ec4): #28773, #28242, alone or with #21776, still fail; #6488 and #10193 are stale and conflict. Only #21776 + our two commits prepare it.
- **#28761** (Stan's issue): six AGC tests fail on lavapipe 26.x, pass on 25.2.8; re-confirmed on 5ff6ec4. Fork PR 7 fixes d16 only.
- **#7345** (RE4, same error family): reporter offered the shader request on 18 Oct, nobody asked. Page ticket ready for Stan.
- **#28476**: oneandonlydean asked the author for a memory rule on NVIDIA only and the 8192 KiB rule elsewhere (not Stan's recommendation; his numbers stand).
- **#13538**: Tamalero (7370253450): with the copy_prop reorder the real 0x1ac4 program passes lower_vars_to_ssa (29,507 return_tmp variables) and then RADV's general optimization loop exceeds 26 GB. No question to Stan.
- **#22944**: head d6eaec1; changes since our measured ac8141c are small. Conflicts textually with fork PR 5 (SpirvBdaRead.cpp).
- **#28316** (flat LDS ordering): open; supersedes fork #2. WaveLdsScope debt follow-up after it merges.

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
