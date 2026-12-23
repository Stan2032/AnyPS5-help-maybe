# Watch list

Read this first before every update check. One row per item; update **Last checked** and **State** on every sweep, even when nothing changed. Times UTC.

How to check (cheap first):
- PR/issue state, updated time, comment count: `gh api -X GET search/issues -f q="repo:boykopovar/AnyPS5 is:pull-request N in:number"` (or `is:issue`). A changed `updated`/comment count means read the thread (web-fetch agent, read the END of the page).
- PR head: `git fetch upstream pull/N/head:refs/remotes/upstream-pr/N` in /home/user/proto-denorm; merge status `git merge-tree --write-tree upstream/main upstream-pr/N`.
- Fork branches: `git fetch origin`; `git merge-tree` vs upstream/main.
- Discussions: web-fetch the discussion page. Mesa MRs: GitLab API `https://gitlab.freedesktop.org/api/v4/projects/mesa%2Fmesa/merge_requests/N` (web pages are blocked by Anubis).
- Mentions of Stan: search `involves:Stan2032 updated:>=<last sweep>` for issues and PRs.

## Upstream PRs

| Item | What we care about | Last checked | State at last check | Waiting on / next |
|---|---|---|---|---|
| #28866 (Stan) | 28515 fix + RE4 wave64 fix + one-mode LOD rule | 2026-12-23 17:14 | open, head bbbed53 (merge of 21776 02054a6, pushed 17:10), clean vs main c75c7a7; 71 pass 5 skip 0 fail x2 Mesas, waterfall 8/8, 28515 1,065,893; "needs rebase" label still shown 17:14, bot pass pending; latest comment is Stan's own (21 Dec), nothing asked; our proofs cost 0.65 ms (28515) / 19 ms (WDL) once per shader 23 Dec 16:05: needs rebase (one block vs merged #31953, resolution in LOG); waiting for relativespace2K. | ticket 57 note; CI approval; 21776 merge |
| #21776 (relativespace2K) | base of #28866 | 2026-12-23 17:05 | open, head 02054a6 (main merged 23 Dec 13:34 author time; #31953 conflict resolved as we tested), clean vs main c75c7a7; Plyxen approved affefa7 before it, review queue. THEMANnt 7989828911 (verbatim, confirmed 23 Dec): our chain check covers the gap, a follow-up is fine, "I wasn't asking to block this PR". NO REPLY NEEDED. After merge: offer 3b0a175 as a small test-only follow-up if relativespace2K has not taken it 23 Dec 16:05: needs rebase (one block vs merged #31953, resolution in LOG); waiting for relativespace2K. | merge |
| #22944 (Ketz7) | PR 5 goes after it | 2026-12-23 10:15 | MERGED 20 Dec - done | merge |
| #30107 (oneandonlydean) | fixes #30095 | 2026-12-23 10:15 | MERGED 11 Dec - done | see main-health row: 40 more #28861 victims |
| #19821 (c1b3r-p3d1a) | covers fork PR 3 (draw key) | 2026-12-11 09:55 | open, head 36ae33a, CONFLICT vs main | none for us |
| #28469 (17bryen) | swizzle question answered | 2026-12-23 10:15 | MERGED 11 Dec - done | none |
| #28476 (17bryen) | Stan's RADV figures | 2026-12-23 10:15 | MERGED 11 Dec - done | none |
| #28780 (GiannisG1) | cache format collisions (Plyxen note) | 2026-12-23 10:15 | MERGED 13 Dec - done | none |
| #29015 / #29025 (brajankw) | overlap with lane-table code | 2026-12-23 10:15 | open, heads 982cc31 / fd02684, both clean vs main; bot label updates only | re-check captures if they merge |
| #29281 (Remi-Bon, GT7 table-call merge) | Stan posted lavapipe test (7846558932) refuse fix (7847994746) SCC fix (7858875957) and site check (7864434753); commits f5225c9 + b93c174 + a814598 + 3ffc8b6 on fork branch test/two-site-table-call-dispatch | 2026-12-23 20:25 | open, head 9ee0a50 (18:01: took our 237fa22 as ceaa3b7, same patch-id, and merged main; no longer needs rebase). Remi-Bon says the SCC case is covered (summary only). Nobody asks Stan anything. Ticket 71 (per-dispatch cost of our own check) still applies: ShaderRegistry.cpp:1530 unchanged; b274971 applies cleanly on 9ee0a50 | second look at ticket 71, 24 Dec or later |
| #29017 (brajankw) | overlap | 2026-12-11 09:55 | MERGED 7 Dec | none |
| #31845 / #31847 / #31863 (BDA written-page pool > 8192 ranges throws; regression from #22944) | PR 5 touches the same store path | 2026-12-23 09:35 | #31863 MERGED 23 Dec 08:21, #31845 closed, #31847 closed; re-verify PR 5 on main | if one merges, re-run PR 5 on main |
| #30841 / #30992 (GT7 split parts miss cube-face-limit specialization) | #29281 area | 2026-12-23 09:35 | #30992 MERGED 22 Dec, #30841 closed | none from us |
| #31125 cryst4lpepsi (wave64 v_readfirstlane sum on 32-lane hosts) | touches readfirstlane emission our wave64 waterfall uses | 2026-12-23 09:35 | MERGED 22 Dec; not yet in #28866 branch; combination check pending | re-check if it merges |
| #31953 DannyOppenheimer (nested table key budget, fixes #31946) | touches ResourceMaterializer like #21776/#28866 | 2026-12-23 16:05 | MERGED 14:57 UTC; caused the conflict on #21776/#28866; Stan comment 7990221495, nothing asked. Second look done 23 Dec 20:25: counts match LOG; #21776 02054a6 uses exactly the CopyRecords(records, false) line we gave |
| #19821 c1b3r-p3d1a (point sprite inputs; replaced our PR 3) | — | 2026-12-21 17:30 | needs rebase (DrawRegisterKey.cpp); oneandonlydean found nothing to change, asked for a GPU run, Linux job did not run | could lavapipe-test after its rebase |
| #28316, #28861, #28875, #29202, #29676 | | 2026-12-11 09:55 | all MERGED (8, 9, 9, 6, 8 Dec) | none |

## Issues / discussions

| Item | Last checked | State at last check | Waiting on / next |
|---|---|---|---|
| #30095 (Stan, flat_apertures since #28861) | 2026-12-11 11:48 | CLOSED by oneandonlydean (7618401555): fixed by #30107; "If the segfault still shows on a build with that commit, please reopen." | full-suite A/B on main with 30107 (main-health row) |
| #29543 (Stan, bindless lavapipe segfault) | 2026-12-11 09:55 | open, 7 comments; cause Mesa MR 45970; #29676 skips on lavapipe | Mesa MR 45970 |
| #32136 (Stan: f64 div_scale test fails on lavapipe 26.1+) | test from #30890; one-line skip fix in the issue | 2026-12-23 10:15 | open; fix PR #32147 (maxcurzi) head 70b3060; Stan confirmation 7988314042 posted 23 Dec; no approval yet | reply from SchmashinPrunes (#30890 author) or maintainers; re-test if the test changes |
| #32241 (LeandroLP23) | embedded vertex fetch keeps a plan after a write to V# words 1-3 | 2026-12-23 13:00 | open; author offers the PR themselves, leave it |
| #32245 (kratagit) | Layer behind a mesh shader stale on AMD Windows driver | 2026-12-23 13:00 | open; needs an AMD card on Windows, not testable here |
| #32146 (maxcurzi) | tests that need /dev/udmabuf imports: buffer_whole_window_store, recorder and others skip or leave out one check | 2026-12-23 15:35 | open, head f9fb009; explains 2 of our 3 new sweep failures, same messages |
| #32148 (maxcurzi) | readfirstlane exchange across narrow subgroups in fault-reporting programs | 2026-12-23 15:55 | open, head 0bb5ebf; explains global_atomics; tested with #28866 + #32146 on main 2ad54a5: no clash, nothing to say |
| #28761 (Stan) | 2026-12-11 09:55 | closed via #29202; d16 test still needs fork PR 7 (Stan's note 7466548653) | PR slot |
| #28515 (PPSA01859) | 2026-12-11 09:55 | open, 13 comments, last upd 3 Dec | #28866 merge |
| #7345 (RE4) | 2026-12-11 09:55 | open, last upd 4 Dec; reporter silent | reporter's shader |
| #12089 (table image_store compile time, Mafia family) | 2026-12-23 16:30 | open; slow numbers are from 27 Oct, before 28469; oneandonlydean asked BunnyFl for a retest on 8 and 14 Dec, no answer; socket1001 (17 Dec, RADV) saw no stall | a retest on current main; our fix is on the fork, unposted |
| #13538 (Tamalero) | 2026-12-11 09:55 | open, 38 comments, last 9 Dec (NIR >20 GB on real program) | none asked of Stan |
| Discussion #21176 (Watch Dogs) | 2026-12-11 09:55 | last comment Stan 4 Dec; Pinos4uro silent since 16 Nov | Pinos4uro |
| #28913 (brajankw tracking) | 2026-12-11 09:55 | open, upd 10 Dec | none |
| #28700 (backlog proposal) | 2026-12-11 09:55 | open, last upd 3 Dec | none |
| Mesa MR 45970 (gallivm empty exec) | 2026-12-11 09:55 | opened (not merged), target main | merge -> #29543 skips can go |

## Main health (local lavapipe checks)

| Check | Last checked | State | Note |
|---|---|---|---|
| flat_apertures_2/4/5 on lavapipe 25.2.8/26.0.8 | 2026-12-11 12:40 | pass on main 3c5153f with skip disabled (a121297) | #30107 skip now redundant |
| agc_driver_resident_heap_mirror on lavapipe 25.2.8/26.0.8 | 2026-12-11 12:40 | passes on main 3c5153f (26.0.8 avx), fixed by a121297 | none |
| agc_driver_image_table_bindless on lavapipe | 2026-12-10 | segfault (Mesa bug); skipped on main by #29676 | Mesa MR 45970 |
| d16_depth_copy on lavapipe 26.2.6+ | 2026-12-06 | fails on main; fork PR 7 fixes | PR slot |
| flat_aperture_lds_bounds | 2026-12-10 | skipped on lavapipe by 4 lines; fork branch removes them | PR slot |
| Upstream main | 2026-12-11 12:40 | ecc8f43 (fork main synced) | a121297 (boykopovar, via #29501 merge 11 Dec) makes llvmpipe unroll the outer BDA loop: on 3c5153f avx 26.0.8, 46/47 of 1b6f32f's failures pass (present_upscale fails); #30107 skip disabled -> flat_apertures 1-5 pass 3/3 on 25.2.8/26.0.8 avx+native, 0 VUID | ticket #50 c30095skip (optional) |

## Fork (Stan2032/AnyPS5-help-maybe)

| Branch | Last checked | Head | vs main | Note |
|---|---|---|---|---|
| main | 2026-12-12 12:40 | febf840 | 0 behind, 0 ahead | synced |
| topic/shader-table-store-shared-texel (fork PR 12) | 2026-12-23 17:00 | 7675f2a | clean vs c75c7a7; conflicts with 19096 | 488 related: 464 pass, 23 skip, 1 known main failure; 4 Mesas; SPIRV-Tools build 63 pass 4 skip; 23 Dec 20:35 on main 95eb0ad: 72 pass 4 skip 0 fail x2 Mesas. Its store-format tests need changing if #19096 lands |
| topic/shader-lane-table-observed-loads (= #28866) | 2026-12-23 17:14 | bbbed53 | clean | on 21776 02054a6; 71 pass 5 skip 0 fail x2 Mesas, wf 8/8, 28515 1,065,893 |
| topic/shader-lane-table-nested-join (PR 9, WDL) | 2026-12-23 17:14 | d6d371c | clean | on #28866 bbbed53; 71 pass 5 skip 0 fail x2 Mesas, wf 8/8, 28515 1,065,893, WDL 1,987,670 |
| fix/agc-depth-convert-sticky-bit (PR 7) | 2026-12-11 09:55 | ebc4d36 | clean | after #28866 |
| fix/agc-flat-lds-bounds-run-on-lavapipe | 2026-12-11 09:55 | 6168d84 | clean | after #28866 |
| topic/shader-bda-store-one-lookup (PR 5) | 2026-12-11 09:55 | 4075260 | clean | after #22944 |
| topic/shader-bda-store-one-lookup-on-22944 | 2026-12-11 17:30 | 49d610e (merge of 22944 7c5aa48) | clean vs main ff75730 | 64/64 BDA-related tests on 25.2.8/26.0.8 avx VVL 0 VUID; red arm fails "2 write lookups", green after; conventions pass |
| topic/shader-spirv-opt-inline (PR 6) | 2026-12-11 01:30 | 640f5e1 | CONFLICT (docs/dev/ENVIRONMENT.md only) | resolve when PR 6 is due |
| topic/agc-draw-snapshot-epoch-zero (PR 4) | 2026-12-11 09:55 | 4ff50c7 | clean | |
| topic/agc-draw-key-point-registers (PR 3) | 2026-12-11 09:55 | 679b787 | CONFLICT | dropped (dup of #19821) |
| topic/lane-table-span-bound (PR 10) | 2026-12-11 09:55 | ef185a7 | CONFLICT | relativespace2K follow-up |
| prep/21776-lane-tables-off-bindless | 2026-12-11 09:55 | 83340a4 | CONFLICT | superseded by 21776 0d71c78 |
| ccr-a0f6b9a2-wgezat (= closed #28235) | 2026-12-11 09:55 | dc4894d | clean | reopen after #28866 |
- Note: after the 11 Dec worker restart this session can't reach upstream's GitHub API or pages (403 'not enabled'); search/issues and git fetch still work; thread text via the web-fetch reader.
