# State (checked 2026-12-04 ~00:45 UTC)

Treat every line as a dated snapshot; re-check live before acting. Results and history: LOG.md, data/audit-2026-12-04.txt.

## Upstream (boykopovar/AnyPS5), main 5ff6ec43658
- **Merging:** oneandonlydean did all 118 merges since 1 Dec. Open-PR limit (CONTRIBUTING): 1 open PR with none merged, 20 with at least one; an over-limit PR is closed automatically, reopen it once another is merged or closed.
- **#28866** (Stan's PR for 28515, opened 4 Dec from topic/shader-lane-table-observed-loads 907e602e9c5): open. Depends on #21776.
- **#28235** (Stan's first PR, CLOSED 4 Dec to free the one-PR slot; reopen after #28866 merges, test fix, head dc4894d199): open, two approvals (MarcZX10, arcwiser), ligmaSec clean Linux run, merges clean with main. Not stuck, just in the backlog: of 133 PRs opened 29 Nov, 20 merged, 102 open. Build/Emscripten runs say "Action required" (not shown to matter). Everything below waits on it.
- **#28515** (PPSA01859): eudaryon got in-game frames on fork branch topic/shader-lane-table-observed-loads (7393089970). oneandonlydean asked for a PR on top of #21776 (7393674050), then said to open it before the roundedShift PR (7395674476). Stan replied (7395120331). 13 comments.
- **#21776** (relativespace2K, waterfall lane tables): head d5b1ba7 (cache format 100), `needs rebase` (conflicts only in ShaderDiskCache.hpp FormatVersion). ligmaSec asked for shader-memory and cache tests on the merged head; we ran them on a hand-merged head (pass, same as main) and wait for the real rebase.
- **Competing PRs for the 28515 shader** (replayed on 5ff6ec4): #28773, #28242, alone or with #21776, still fail; #6488 and #10193 are stale and conflict. Only #21776 + our two commits prepare it.
- **#28761** (Stan's issue): six AGC tests fail on lavapipe 26.x, pass on 25.2.8; re-confirmed on 5ff6ec4. Fork PR 7 fixes d16 only.
- **#7345** (RE4, same error family): reporter offered the shader request on 18 Oct, nobody asked. Page ticket ready for Stan.
- **#28476**: oneandonlydean asked the author for a memory rule on NVIDIA only and the 8192 KiB rule elsewhere (not Stan's recommendation; his numbers stand).
- **#13538**: Tamalero (7370253450): with the copy_prop reorder the real 0x1ac4 program passes lower_vars_to_ssa (29,507 return_tmp variables) and then RADV's general optimization loop exceeds 26 GB. No question to Stan.
- **#22944**: head d6eaec1; changes since our measured ac8141c are small. Conflicts textually with fork PR 5 (SpirvBdaRead.cpp).
- **#28316** (flat LDS ordering): open; supersedes fork #2. WaveLdsScope debt follow-up after it merges.

## Fork (Stan2032/AnyPS5-help-maybe). Fork main = upstream 5ff6ec43658 (synced 4 Dec). All branches merge clean with it.
| # | Branch | Upstream plan |
|---|---|---|
| 1 | ccr-a0f6b9a2-wgezat | Is #28235 |
| 2 | topic/shader-flat-lds-wave-order | Closed, superseded by #28316 |
| 3 | topic/agc-draw-key-point-registers | After #28235 merges |
| 4 | topic/agc-draw-snapshot-epoch-zero | With #3 |
| 5 | topic/shader-bda-store-one-lookup | Stan's call; overlaps #22944 (say which goes first) |
| 6 | topic/shader-spirv-opt-inline | Stan's call, after #5 |
| 7 | fix/agc-depth-convert-sticky-bit (ebc4d36d2a8) | roundedShift PR; page Waiting ticket 2; after the 28515 PR |
| 8 | topic/shader-lane-table-observed-loads (907e602e9c5) | 28515 PR; page Waiting ticket 1; first once #28235 merges. Merge 21776's current head in first (branch lacks d5b1ba7) |

Fork PR bodies 3-5 had bare upstream #N, and those did show on upstream pages (#28235 lists fork #2 and #3). Rewritten without # on 4 Dec; upstream-ready originals in data/fork-pr-bodies/. Existing cross-reference events stay.

## Other branches
- `bench/compute-shader-cost`: measurement tools.
- `notes/claude-context`: this branch.

## Known failing on upstream main (not ours), last full list 2026-12-01 at 483b81fb5a4
- Claimed by open PRs (checked 29 Nov): image_d16_load (#28115), image_filter_mode_three (#27671), gcn_multisample_color_fill (#27800), upload_cache_read_only_flush (#28086), write_back_guest_newer (#28124), flat_aperture_lds_bounds (#28316), draw_recipe_data (flaky; #28235).
- Lavapipe device limit: depth_fewer_samples. Rare flake: dumped_constant_capture. GTX 1050 flake: depth_plane_sampling_per_use (1 of 8 sweeps).
- Lavapipe 26.x only: the six #28761 tests.

## Session limits
- Scheduled wake-ups into this session fail (ACCESS_DENIED) since ~1 Dec; all self-reminders disabled. Fresh-session scheduled task offered to Stan, no answer yet.
- No upstream posting from here (needs push access). Upstream REST and attachments blocked; git fetch, search API and web-fetch work.
