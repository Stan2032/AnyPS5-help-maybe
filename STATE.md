# State (checked 2026-12-01)

## Upstream (boykopovar/AnyPS5)
- **#28235** (Stan's first PR, test fix, head dc4894d199): open. Two contributor approvals, plus one Windows/AMD run that passed. No maintainer activity. Upstream allows 1 open PR per author until one merges, so everything below waits on it.
- **#22944** (Ketz7, written-page bits): open. Head moved from ac8141c76cc (which we measured) to 6c246d9 on Nov 30. CodeRabbit raised two minor points. Stan posted our RADV comment on Nov 30.
- **#28316** (peacocksir, flat LDS ordering): open. It supersedes fork #2. Our extra WaveLdsScope change is the debt entry it records; follow up after it merges.
- **#13538** (RADV compile OOM): open. Stan posted the copy_prop_vars re-test and patch on Dec 1 (comment 7311086629), and the pre-inlining follow-up (7312094575, edited 14:25 to point at fork PR 6), and the GTX 1050 NVIDIA results (7317119543). The thread had 31 comments after that. After them, dantdmdarealguy (Dec 1, RTX 5080, driver 621.14): the 0x1ac4 module (2.97M words) now compiles in 11.2 min at a 32 GB peak on NVIDIA. The cost is per callee (34 callees; image sample switches and BDA calls). Upstream PR 28469 cuts it ~30%. No reply to Stan's comments yet. Watch for anyone testing the patch on a title.
- **13538, three new comments on 2 Dec (34 total; read only as page summaries, verbatim text pending from the PC):**
  - Tamalero (7332668098): ran the copy_prop reorder on the *real* 0x1ac4 program (about 2.5M words, Mesa main a667be68f1). The summaries say it gets the program past copy_prop_vars, "but the same kind of growth then moves into the" next stage, still about 20.5 GB. If so, the one-line patch fixes the synthetic cases but not the real program.
  - dantdmdarealguy (7332858725): tested fork PR 5 on the real 0x1ac4 and 0x1b14 programs, NVIDIA 621.14. Little gain: about 1,090,560 to 1,050,461 ms. Summary quote: "the trend doesn't carry over to this program, because it has almost no BDA stores." So PR 5's synthetic numbers don't transfer to this title.
  - dantdmdarealguy (7342346228): pointer-keyed specialization would cut at most about 18% of callee words; "I'm not pursuing it."
  - Also: dantdmdarealguy measured PR 28469 on 0x1ac4 / RTX 5080: 670,027 to 530,378 ms, peak 32.0 to 27.6 GB; "The NVIDIA compile now finishes."
- **Mesa 16737** (Tamalero's report, gitlab.freedesktop.org): hakzsam asked for a re-test of main on Dec 1. Stan will not post on GitLab. Read it with the saved token: `curl https://gitlab.freedesktop.org/api/v4/projects/mesa%2Fmesa/issues/16737/notes?sort=desc`. Previously: The newest comment is gccody's, Nov 30: on an RTX 3080, the 0x1ac4 compile had not returned after 8 min, so NVIDIA is slow on it too.
- **#28200**: closed. The reporter confirmed that #28163 fixed it. Nothing left to do.

## Fork PRs (Stan2032/AnyPS5-help-maybe), all drafts. Fork main = upstream c1601e56d53 (synced 3 Dec ~23:00 UTC); all branches merge clean with it (data/audit-2026-12-03.txt)
| # | Branch | Upstream plan |
|---|---|---|
| 1 | ccr-a0f6b9a2-wgezat | Is #28235 |
| 3 | topic/agc-draw-key-point-registers | Open upstream after #28235 merges |
| 4 | topic/agc-draw-snapshot-epoch-zero | Open with #3 |
| 5 | topic/shader-bda-store-one-lookup (40752607e40) | Stan's call; after #3 and #4 |
| 2 | topic/shader-flat-lds-wave-order | Closed, superseded by #28316 |
| 6 | topic/shader-spirv-opt-inline | Opt-in inline mode for Mesa drivers; Stan's call, after #5 |
| 7 | fix/agc-depth-convert-sticky-bit (ebc4d36d2a8) | The roundedShift fix the maintainer asked for on 28761: Stan opens it upstream once 28235 merges (maintainer: "please open it yourself once #28235 is merged"). Pushed 3 Dec after Stan posted the reply linking it. |
| 8 | topic/shader-lane-table-observed-loads (907e602e9c5) | Two commits on upstream PR 21776's head d0ac694 for the 28515 shader (PPSA01859). Offered to 21776's author (COMMENTS 17), or a follow-up after 21776 merges. Pushed with Stan's OK, 3 Dec. |

## Other branches
- `topic/shader-spirv-opt-inline` (640f5e12619): opt-in `APS5_SPIRV_OPT=inline`, fork draft PR 6 (pushed with Stan's OK, 2026-12-01). Upstream only on his call, after the queue.
- `bench/compute-shader-cost`: measurement tools (pushed, approved).
- `scratch/p22944-plus-5` (42522f52c3a): local only. It is #22944 (ac8141c) plus #5, without the note call.
- `notes/claude-context`: this branch.

## Known failing on upstream main (not ours), checked 2026-12-01 at 483b81fb5a4
- **Claimed by open PRs** (PR numbers last checked live on Nov 29):
  - image_d16_load (#28115);
  - image_filter_mode_three (#27671);
  - gcn_multisample_color_fill (#27800);
  - upload_cache_read_only_flush (#28086);
  - write_back_guest_newer (#28124);
  - flat_aperture_lds_bounds (#28316);
  - draw_recipe_data (flaky; #28235).
- **Lavapipe device limit:** depth_fewer_samples.
- **Rare flake:** dumped_constant_capture (1 of 2 parallel sweeps).
- **NVIDIA (GTX 1050, Windows) flake:** depth_plane_sampling_per_use failed 1 of 8 parallel ^agc_ sweeps (17:05 Dec 1), 0 of 41 solo runs; 0 of 40 on lavapipe here (solo and loaded). No logged Windows event explains it. Not reported; report only if it recurs.

## Open choices for Stan
- Reword the fork PR bodies so they don't cross-reference upstream pages? (A `#N` mention in a fork PR shows on the upstream page.)
- The fork description text (the proxy blocks Claude from setting it).
