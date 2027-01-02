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
| #32972 (Stan) | d16_depth_copy fix (fork PR 7) | 2026-12-31 11:36 | merged, done |
| #33737 (Stan) | draws can reuse an old copy of game memory; topic/agc-draw-snapshot-epoch-zero 716486ad2ca | 2026-12-31 11:36 | merged 28 Dec, done |
| #35550 (Stan) | Branches, normal PR; answer review | 2027-01-02 18:30 | open, head ce4d8a15fc4, CodeRabbit only: no findings |
| #35549 (Stan) | Pointers, normal PR; answer review; Evergate and Computed go on top as drafts | 2027-01-02 18:30 | open, head 60089d923dd (tighter test pushed 2 Jan), CodeRabbit only: one minor point, fixed |
| #35408 (Stan) | Skipped, normal PR; answer review | 2027-01-02 13:26 | open, head 80b7b701a44, body as prepared, c=1 (page shows no human comment or review) |
| #35407 (Stan) | Choice, DRAFT, depends on #34602; update, re-test and tell Stan to press Ready for review when #34602 merges | 2027-01-02 16:53 | open draft, head a072e4903ac (lane number fix pushed 16:52), c=3: CodeRabbit finding confirmed and fixed; text replaced by Stan 17:52, checked the same |
| #35376 (Stan) | Rounding, DRAFT, depends on #35010; update, re-test and tell Stan to press Ready for review when #35010 merges | 2027-01-02 16:53 | open draft, head efe50843bed, c=3 (CodeRabbit review: no actionable comments, risk 1 of 5; overlap bot lists PRs touching agc_driver_image_table_tests.cmake); no person yet; bots only on 2 Jan 15:42, nothing to act on |
| #35010 (Stan) | table store DST_SEL channel rule; PR 12 and the rounding fix build on it | 2027-01-02 16:53 | open, head 1e63fb390fe, clean with main 273b365bdce, 3 comments (B-Howell RTX 4080 SUPER pass, two bots); nobody asks anything; bots only on 2 Jan 15:42, nothing to act on |
| #34931 (Stan) | capture-pair tool; watch Windows/macOS test results, CodeRabbit | 2027-01-02 01:00 | merged 1 Jan; nothing to watch unless someone reports a fault in the tool |
| #33977 (Stan) | header check once; perf numbers missing expected; watch for title captures | 2027-01-02 11:34 | open, head f879e021bba, clean with main 273b365bdce; no reply since our 31 Dec comment (c=5); perf numbers missing; 2 Jan 11:03 only got the labels shader and agc |
| #33738 (Stan) | three tests that can fail on a busy machine; fix/agc-tests-idle-store-race 0766d635071 | 2026-12-31 11:36 | merged, done |
| #33739 (Stan) | stop skipping four tests that work again; fix/agc-flat-lds-bounds-run-on-lavapipe 8f3899aa029 | 2026-12-31 11:36 | merged, done |
| #33740 (Stan) | three tests that fail at random on main; fix/agc-tests-dma-queue-empty 33fdf8721dc | 2026-12-31 11:36 | merged, done |
| #35212 (Stan, PR 5, one BDA write lookup) | tested on main 9576b38e3cf; overlaps #32535 | 2027-01-02 09:55 | open, head 9c060de42b9, clean with main 273b365bdce; 2 Jan fromthemoonx: no fault found, 261 tests pass on an RTX 3060, their three titles do not use the code; perf numbers missing; github-actions lists #33865 as overlapping |
| #34602 (oneandonlydean, descriptor webs under one EXEC) | my per-lane texture choice builds on it | 2027-01-02 12:52 | open, head 224e155b2a2, merges cleanly with main, no human approval yet |
| #28242 (notaxeltv, ReadLane as a table key) | neighbour of the same work, other functions | 2027-01-01 19:00 | open, head 2a9077ef246, needs rebase |
| #35184 (Stan, in-place texel waterfalls) | tested on main 3a1e7586c0e, driver unchanged to 9576b38e3cf; merges and passes with #28866 locally | 2027-01-02 09:55 | MERGED 2 Jan 05:14 UTC by oneandonlydean (1cfbe45054e) | done; watch for follow-up breakage |
| #35094 (Stan, bindless tests back on lavapipe) | passes on main 84064b08c32; test files only; watch agc_driver_bindless_images_heap and runtime_address_sync in CI | 2027-01-02 01:00 | merged 1 Jan; nothing to watch unless CI skips or fails the tests |
| #35024 (bt-rs, D16 reads keep the upper half on PS5) | whether Nawid3333 or bt-rs sends the code fix; offer a lavapipe run then | 2027-01-01 12:09 | open, docs only, fix not written yet |
| #28866 (Stan) | our 28515 fix, on 21776 | 2027-01-02 11:34 | open, head 27b2255ab55; nothing new since eudaryon 31 Dec; maintainers will merge main (30 Dec: "You do not need to do anything"); do not push. Private merge with main 273b365bdce: one conflict, two test lists; lane tests pass at 8 and 32 lanes |
| #29101, #29121, #29123 (brajankw), #29679 (17bryen), #30801 (IvanFogel) | conflict next to the skip our bindless PR removes | 2027-01-01 02:26 | all open, all "needs rebase"; none removes the skip |
| #35040 (Remi-Bon, bindless revalidation) | same heap code our bindless tests run | 2027-01-01 02:26 | open, 538346ca8a6; with our branch 34 pass, 2 skip on two Mesas; nobody asked, no comment |
| #33522 (Stan) | kept-owner try_emplace | 2026-12-31 11:36 | closed as duplicate; #33465 merged |
| #32219 (DannyOppenheimer, merged) | 2026-12-24 15:20 | merged 24 Dec 14:43 | its test agc_driver_image_resinfo_dimension fails on lavapipe 26.0.8 (one MIN_LOD row) and 25.2.8 (old Mesa bug), passes 26.2.6; unreported | held note data/resinfo/held_note.md | second look 26 Dec |
| #21776 (relativespace2K) | base of 28866 | 2027-01-01 01:23 | MERGED 1 Jan 00:18 UTC (21c51a994ca, oneandonlydean) | done; watch for follow-up breakage |
| #19821 (c1b3r-p3d1a) | covers fork PR 3 (draw key) | 2026-12-31 11:36 | open, needs rebase |
| #29015 / #29025 (brajankw) | overlap with lane-table code | 2026-12-31 11:36 | both merged (29025 30 Dec) |
| #21669 / #32445 | idle-store fix / formatted_buffer_once | 2026-12-31 11:36 | both merged |
| #19096 | conflicts with PR 12 | 2026-12-31 11:36 | MERGED 30 Dec: fork PR 12 now conflicts in SpirvImageEmitter.cpp and ImageTable.cpp, rework possible |
| #24523 | overlaps PR 12 (packed table images) | 2026-12-31 11:36 | open, needs rebase |
| #32535 (Vemast, BDA writes) | flat_apertures already explained on the thread by oneandonlydean; only our compile cost is new; draft held in data/32535 | 2026-12-31 11:36 | open, perf numbers missing |
| #32644 (Nawid3333, wave LDS order) | additive one-line conflict with #21776 | 2026-12-31 11:36 | MERGED 28 Dec |
| #32555 (Vemast) | conflicts with PR 6 in SpirvOptimizer.cpp (#32618 merged 25 Dec) | 2026-12-31 11:36 | open, needs rebase |
| #32474 (MarcZX10, reused image tables) / #32472 (sampled array views) | same area as our table branches | 2026-12-31 11:36 | open, both |
| #27779 / #27947 / #29025 / #28132 (adjusted S# tables, issue #32091) | same tracker file as #28866; a retail title aborts on it | 2026-12-31 11:36 | both closed 31 Dec after #29025 merged |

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
| #29543 (Stan, bindless lavapipe segfault) | 2026-12-31 11:36 | 2027-01-01 02:26 |
| #32136 (Stan: f64 div_scale test fails on lavapipe 26.1+) | test from #30890; one-line skip fix in the issue | 2026-12-31 11:36 | closed 23 Dec |
| #32241 (LeandroLP23) | embedded vertex fetch keeps a plan after a write to V# words 1-3 | 2026-12-24 15:28 | open; author has PR #32371 |
| #32245 (kratagit) | Layer behind a mesh shader stale on AMD Windows driver | 2026-12-24 15:28 | open; Ketz7 has PRs #32390 and #32464 |
| #32146 (maxcurzi) | tests that need /dev/udmabuf imports: buffer_whole_window_store, recorder and others skip or leave out one check | 2026-12-23 15:35 | open, head f9fb009; explains 2 of our 3 new sweep failures, same messages |
| #32148 (maxcurzi) | readfirstlane exchange across narrow subgroups in fault-reporting programs | 2026-12-24 09:40 | MERGED into main 07e1aab | none |
| #28761 (Stan) | 2026-12-24 15:28 | closed via #29202; d16 test still needs fork PR 7 (Stan's note 7466548653) | PR slot |
| #35167 (BG3, black 3D scene) | rubens-lopes + Nawid3333, active today. Cause narrowed to FSR 2 auto exposure: the pass averages 16x16 texels of level 5 (960x540 R16F, 10 levels) but writes only rows 0-14; row 15 holds leftovers. Two tests asked for (APS5_NO_GUEST_NEWER_KEEP=1; who_wrote_memory.py). Nobody has announced a PR. Could offer a lavapipe reproducer once the writer of row 15 is known | 2027-01-01 23:05 |
| #35178 (read after a DCC key clear by compute) | Nawid3333, found with random draws/clears/reads against a CPU model (so the resource cache side is being random-tested by them; we do the recompiler). No PR on purpose, needs to know who wrote the keys last | 2027-01-01 23:05 |
| #35256 / #35257 (Remi-Bon: shared span lookup on AMD; spilled lanes after a continued table call) | merge cleanly with #33977 and #35212; #35256 names both. Test its new form with our memory random tests (forced on lavapipe) | 2027-01-01 23:05 |
| #34350 (loydmathis2004-source, PPSA03671, table call with LDS) | 2026-12-31 11:36 | 2027-01-01 23:05: David-cmrg pushed 4 commits on their fork 31 Dec ("continue table calls in programs that use LDS"), so it is being worked on; no PR yet |
| #28515 (PPSA01859) | 2027-01-02 09:55 | open, 15 comments; 2 Jan oneandonlydean asked for our PR, then withdrew it ("No action needed on my side."); no reply needed |
| #7345 (RE4) | 2026-12-31 11:36 | open, 21 comments, unchanged since 17 Dec |
| #12089 (table image_store compile time, Mafia family) | 2026-12-31 11:36 | open, unchanged |
| #13538 (Tamalero) | 2026-12-31 11:36 | open, unchanged |
| Discussion #21176 (Watch Dogs) | 2026-12-11 09:55 | last comment Stan 4 Dec; Pinos4uro silent since 16 Nov | Pinos4uro |
| #28913 (brajankw tracking) | 2026-12-31 11:36 | open |
| #28700 (backlog proposal) | 2026-12-31 11:36 | open |
| Mesa MR 45970 (gallivm empty exec) | 2026-12-31 11:36 | open, no change since 9 Dec |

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
| topic/shader-spirv-opt-inline (PR 6) | 2026-12-31 19:11 | 07e4645 | shelved: small gain, opt-in, see LOG | do not re-test on each main | shelved |
| topic/shader-bda-store-one-lookup-on-main (PR 5, the current one) | 2026-12-24 19:26 | e3b9c8d (pushed) | clean vs 2f100d1; test fix for shader_memory_decoder_tolerance; 275 bda/buffer/flat/scalar/recompiler tests: 259 pass 15 skip 1 fail on 26.0.8 and 25.2.8, the fail is guest_net_buffer_validation (container has no IPv6: socket(AF_INET6) = EAFNOSUPPORT) | first after #28866 |
| fix/agc-depth-convert-sticky-bit (PR 7) | 2026-12-24 15:28 | 79d7a9b | clean vs 2c78026; in the combined tree of 24 Dec (0 failures from it) | after #28866 |
| fix/agc-flat-lds-bounds-run-on-lavapipe | 2026-12-24 16:40 | 8f3899a (on main 2ed5421) | also drops the out-of-date FlatApertures 2/4/5 skip; 4 Mesas pass, control crashes as expected | after #28866 |
| topic/agc-draw-snapshot-epoch-zero (PR 4) | 2026-12-24 16:41 | 716486a (on main 760e7e2) | conflict resolved; 172 recorder tests, 0 fail; control fails only its own test | |
| fix/agc-tests-idle-store-race | 2026-12-25 16:15 | 98dd6a4acc0 (on main 6abc879) | five tests, the full list on that main | PR after the queue |
| fix/agc-tests-lavapipe-limits (NEW) | 2026-12-24 16:40 | 0fe8391 (on main 2ed5421) | skips the resinfo MIN_LOD row and the two-sample layered cases where the device cannot run them; both failures are on main and unreported | second look 26 Dec (data/lavapipe-limits), then decide: report or PR |
| prep/21776-nonuniform-chain | 2026-12-24 15:28 | 3b0a175 | CONFLICT | redo after #21776 merges, offer only if not taken |
| bench/compute-shader-cost | 2026-12-24 15:28 | 1cca01a | clean | measurement tools |
| ccr-a0f6b9a2-wgezat (= closed #28235) | 2027-01-02 00:55 | 47a3184 | clean | not needed any more: #29050 fixed the race on main; do not reopen |
| superseded, kept: topic/shader-bda-store-one-lookup, ...-on-22944, topic/shader-lane-table-wave64-halves, topic/lane-table-span-bound (PR 10), topic/agc-draw-key-point-registers (PR 3), topic/shader-flat-lds-wave-order, base/pr21776-a18f8b8, prep/21776-lane-tables-off-bindless, prep/21776-merge-main-ff62088, prep/28866-pr9-on-main-ff62088, prep/31669-*, test/table-call-merge-*, test/two-site-table-call-dispatch | 2026-12-24 15:28 | - | CONFLICT | no longer needed; deleting them needs Stan's OK |
- Note: after the 11 Dec worker restart this session can't reach upstream's GitHub API or pages (403 'not enabled'); search/issues and git fetch still work; thread text via the web-fetch reader.
| fork fix/agc-kept-owner-lookup | draw_allocations regression from #27343; held draft | 26 Dec 21:14 | re-check main line and new PRs before use |
