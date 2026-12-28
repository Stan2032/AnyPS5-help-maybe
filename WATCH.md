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
| #32972 (Stan) | d16_depth_copy fix (fork PR 7) | 2026-12-27 12:15 | MERGED 27 Dec 12:00 by oneandonlydean | done |
| #33737 (Stan) | draws can reuse an old copy of game memory; topic/agc-draw-snapshot-epoch-zero 716486ad2ca | 2026-12-27 23:57 | OPEN since 23:55, text matches data/pr4/pr_body.md; only CodeRabbit so far | watch reviews, labels, CI |
| #33977 (Stan) | header check once; perf numbers missing expected; watch for title captures | 28 Dec 13:46 | c54c8578913, open |  |
| #33738 (Stan) | three tests that can fail on a busy machine; fix/agc-tests-idle-store-race 0766d635071 | 2026-12-27 23:57 | OPEN since 23:55, text matches data/race/pr_body.md; only CodeRabbit so far | watch reviews, labels, CI; MERGED 28 Dec |
| #33739 (Stan) | stop skipping four tests that work again; fix/agc-flat-lds-bounds-run-on-lavapipe 8f3899aa029 | 2026-12-27 23:57 | OPEN since 23:55, text matches data/flat/pr_body.md; only CodeRabbit so far | watch reviews, labels, CI; MERGED 28 Dec |
| #33740 (Stan) | three tests that fail at random on main; fix/agc-tests-dma-queue-empty 33fdf8721dc | 2026-12-27 23:57 | OPEN since 23:55, text matches data/dma/pr_body.md; only CodeRabbit so far | watch reviews, labels, CI; MERGED 28 Dec |
| #28866 (Stan) | our 28515 fix, on 21776 | 2026-12-27 23:57 | open, d839abe2c7d (has 21776 a4ef71bd2a4) | when 21776 or main moves: merge, verify, push |
| #33522 (Stan) | kept-owner try_emplace | 2026-12-27 16:02 | CLOSED 27 Dec 15:39 by oneandonlydean as duplicate of 33465 (ciurlaro, opened 12:26, merged 15:50) | none; 8124038976 read, optional suggestion only, 33465 already merged |
| #32219 (DannyOppenheimer, merged) | 2026-12-24 15:20 | merged 24 Dec 14:43 | its test agc_driver_image_resinfo_dimension fails on lavapipe 26.0.8 (one MIN_LOD row) and 25.2.8 (old Mesa bug), passes 26.2.6; unreported | held note data/resinfo/held_note.md | second look 26 Dec |
| #21776 (relativespace2K) | base of 28866 | 2026-12-27 16:02 | open, d51ad3d; conflicts with main bf55c82 in ShaderDiskCache.cpp (two field counts) since 32758 merged | on update or merge: update 28866 |
| #19821 (c1b3r-p3d1a) | covers fork PR 3 (draw key) | 2026-12-24 15:28 | open, head moved to 80dd0ce | none for us |
| #29015 / #29025 (brajankw) | overlap with lane-table code | 2026-12-25 13:33 | 29015 merged; captures re-checked on main 08b8409, it does not cover them. 29025 open | re-check captures if 29025 merges |
| #21669 / #32445 | idle-store fix / formatted_buffer_once | 2026-12-25 15:15 | both merged (in main 6abc879) | re-verify our race branch on it |
| #19096 | conflicts with PR 12 | 2026-12-24 17:55 | open, "review queue" | if it lands first, PR 12 test needs changing |
| #24523 | overlaps PR 12 (packed table images) | 2026-12-24 15:28 | open, "needs rebase" | none yet |
| #32535 (Vemast, BDA writes) | flat_apertures already explained on the thread by oneandonlydean; only our compile cost is new; draft held in data/32535 | 2026-12-25 15:15 | open, head e0f1c2036ab, "perf numbers missing" | second look 26 Dec: is the cost worth a comment? |
| #32644 (Nawid3333, wave LDS order) | additive one-line conflict with #21776 | 2026-12-25 11:07 | open | keep both lines when either merges |
| #32555 (Vemast) | conflicts with PR 6 in SpirvOptimizer.cpp (#32618 merged 25 Dec) | 2026-12-25 13:11 | open | re-measure PR 6 if it lands |
| #32474 (MarcZX10, reused image tables) / #32472 (sampled array views) | same area as our table branches | 2026-12-24 15:28 | open; text merges clean with all nine branches; not tested together | test together if one lands |
| #27779 / #27947 / #29025 / #28132 (adjusted S# tables, issue #32091) | same tracker file as #28866; a retail title aborts on it | 2026-12-24 19:26 | heads unchanged. Our 10 branches + 27779+27947: 184 pass 11 skip 0 fail on 26.0.8, 183/11 on 25.2.8 (image_table hit its 30 s limit); our branches + 29025: 186/11/0 on both; 0 VUID, layer loaded. Control (our tracker without the PR) fails with "GetSamplerResource dword 0 is not a valid runtime value". 28132 conflicts with main; 29025 conflicts with 27779+27947 | nothing to add: tested by others on Windows, RADV, NVIDIA; re-run our branches if one merges |

### Finished (no longer checked)

- #22944 merged 20 Dec: PR 5 no longer waits for it (topic/shader-bda-store-one-lookup-on-main)
- #30107 merged 11 Dec
- #28469 merged 11 Dec
- #28476 merged 11 Dec
- #28780 merged 13 Dec
- #29281 merged 24 Dec with five commits by Stan
- #29017 merged 7 Dec
- #31863 merged 23 Dec; #31845 and #31847 closed
- #30992 merged 22 Dec; #30841 closed
- #31125 merged 22 Dec; in the combined tree since 24 Dec, waterfall 8 of 8
- #31953 merged 23 Dec
- #28316, #28861, #28875, #29202, #29676 merged 6-9 Dec

## Issues / discussions

| Item | Last checked | State at last check | Waiting on / next |
|---|---|---|---|
| #30095 (Stan, flat_apertures since #28861) | 2026-12-11 11:48 | CLOSED by oneandonlydean (7618401555): fixed by #30107; "If the segfault still shows on a build with that commit, please reopen." | full-suite A/B on main with 30107 (main-health row) |
| #29543 (Stan, bindless lavapipe segfault) | 2026-12-24 15:28 | open, 11 comments, last 14 Dec; Mesa MR 45970 still open | Mesa MR 45970 |
| #32136 (Stan: f64 div_scale test fails on lavapipe 26.1+) | test from #30890; one-line skip fix in the issue | 2026-12-24 15:28 | CLOSED 23 Dec by #32147 (merged 22:59) | none |
| #32241 (LeandroLP23) | embedded vertex fetch keeps a plan after a write to V# words 1-3 | 2026-12-24 15:28 | open; author has PR #32371 |
| #32245 (kratagit) | Layer behind a mesh shader stale on AMD Windows driver | 2026-12-24 15:28 | open; Ketz7 has PRs #32390 and #32464 |
| #32146 (maxcurzi) | tests that need /dev/udmabuf imports: buffer_whole_window_store, recorder and others skip or leave out one check | 2026-12-23 15:35 | open, head f9fb009; explains 2 of our 3 new sweep failures, same messages |
| #32148 (maxcurzi) | readfirstlane exchange across narrow subgroups in fault-reporting programs | 2026-12-24 09:40 | MERGED into main 07e1aab | none |
| #28761 (Stan) | 2026-12-24 15:28 | closed via #29202; d16 test still needs fork PR 7 (Stan's note 7466548653) | PR slot |
| #28515 (PPSA01859) | 2026-12-24 15:28 | open, 13 comments, last 3 Dec; waits for #28866 | #28866 merge |
| #7345 (RE4) | 2026-12-24 15:28 | open, 21 comments, last 17 Dec (Stan asked for a test of #28866); no tester yet | reporter's shader |
| #12089 (table image_store compile time, Mafia family) | 2026-12-24 15:28 | open, 6 comments, last 17 Dec | a retest on current main; our fix is on the fork, unposted |
| #13538 (Tamalero) | 2026-12-24 15:28 | open, 38 comments, last 9 Dec | none asked of Stan |
| Discussion #21176 (Watch Dogs) | 2026-12-11 09:55 | last comment Stan 4 Dec; Pinos4uro silent since 16 Nov | Pinos4uro |
| #28913 (brajankw tracking) | 2026-12-24 15:28 | open, 4 comments, last 22 Dec | none |
| #28700 (backlog proposal) | 2026-12-24 15:28 | open, 4 comments, last 20 Dec | none |
| Mesa MR 45970 (gallivm empty exec) | 2026-12-24 15:28 | opened, 3 notes, last touched 9 Dec, no milestone | merge -> #29543 skips can go |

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
| main | 2026-12-24 15:28 | 2c78026 | 0 behind, 0 ahead | synced |
| topic/shader-table-store-shared-texel (fork PR 12) | 2026-12-25 13:33 | 931225c | clean vs 760e7e2; conflicts with 19096 | main b858c65 merged 24 Dec: 241 pass 14 skip 0 fail x2 Mesas (255 tests), 52 store formats match, 0 VUID, conventions pass. The six signed formats of 17623 are refused for table images on main, so not added to the test | after #28866 |
| topic/shader-lane-table-observed-loads (= #28866) | 2026-12-24 15:28 | 2f9ca42 | clean | on 21776 165e284 + main b858c65; 74 pass 13 skip 0 fail x2 Mesas, wf 8/8, 28515 906,194 |
| topic/shader-lane-table-nested-join (PR 9, WDL) | 2026-12-25 13:33 | 8fff9a2 | clean vs 08b8409 | STILL NEEDED for WDL;  on #28866 2f9ca42; 74 pass 13 skip 0 fail x2 Mesas, wf 8/8, 28515 906,194, WDL 1,725,175 |
| topic/shader-spirv-opt-inline (PR 6) | 2026-12-25 13:33 | 07e4645 | clean vs 08b8409, inline mode now validates call-free modules | SPIRV-Tools build: 6 pass 0 fail; conventions pass | low priority |
| topic/shader-bda-store-one-lookup-on-main (PR 5, the current one) | 2026-12-24 19:26 | e3b9c8d (pushed) | clean vs 2f100d1; test fix for shader_memory_decoder_tolerance; 275 bda/buffer/flat/scalar/recompiler tests: 259 pass 15 skip 1 fail on 26.0.8 and 25.2.8, the fail is guest_net_buffer_validation (container has no IPv6: socket(AF_INET6) = EAFNOSUPPORT) | first after #28866 |
| fix/agc-depth-convert-sticky-bit (PR 7) | 2026-12-24 15:28 | 79d7a9b | clean vs 2c78026; in the combined tree of 24 Dec (0 failures from it) | after #28866 |
| fix/agc-flat-lds-bounds-run-on-lavapipe | 2026-12-24 16:40 | 8f3899a (on main 2ed5421) | also drops the out-of-date FlatApertures 2/4/5 skip; 4 Mesas pass, control crashes as expected | after #28866 |
| topic/agc-draw-snapshot-epoch-zero (PR 4) | 2026-12-24 16:41 | 716486a (on main 760e7e2) | conflict resolved; 172 recorder tests, 0 fail; control fails only its own test | |
| fix/agc-tests-idle-store-race | 2026-12-25 16:15 | 98dd6a4acc0 (on main 6abc879) | five tests, the full list on that main | PR after the queue |
| fix/agc-tests-lavapipe-limits (NEW) | 2026-12-24 16:40 | 0fe8391 (on main 2ed5421) | skips the resinfo MIN_LOD row and the two-sample layered cases where the device cannot run them; both failures are on main and unreported | second look 26 Dec (data/lavapipe-limits), then decide: report or PR |
| prep/21776-nonuniform-chain | 2026-12-24 15:28 | 3b0a175 | CONFLICT | redo after #21776 merges, offer only if not taken |
| bench/compute-shader-cost | 2026-12-24 15:28 | 1cca01a | clean | measurement tools |
| ccr-a0f6b9a2-wgezat (= closed #28235) | 2026-12-24 15:28 | 47a3184 | clean | reopen after #28866 |
| superseded, kept: topic/shader-bda-store-one-lookup, ...-on-22944, topic/shader-lane-table-wave64-halves, topic/lane-table-span-bound (PR 10), topic/agc-draw-key-point-registers (PR 3), topic/shader-flat-lds-wave-order, base/pr21776-a18f8b8, prep/21776-lane-tables-off-bindless, prep/21776-merge-main-ff62088, prep/28866-pr9-on-main-ff62088, prep/31669-*, test/table-call-merge-*, test/two-site-table-call-dispatch | 2026-12-24 15:28 | - | CONFLICT | no longer needed; deleting them needs Stan's OK |
- Note: after the 11 Dec worker restart this session can't reach upstream's GitHub API or pages (403 'not enabled'); search/issues and git fetch still work; thread text via the web-fetch reader.
| fork fix/agc-kept-owner-lookup | draw_allocations regression from #27343; held draft | 26 Dec 21:14 | re-check main line and new PRs before use |
