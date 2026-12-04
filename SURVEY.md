# Upstream survey (2026-12-02, main fc294cbbb53)

292 open issues; 163 mention a title (PPSA/CUSA). Ranked by activity; checked for open PRs with search/issues. Refresh this before each new pick.

## Most issues fixed in one go (all 292 open issues, 2 Dec)
Stan's measure: which single fix resolves the most issues at once, among fixes we can do.

| Shared cause | Open issues | Doable by us? |
|---|---|---|
| Exports that "need readings from the firmware module" | ~31 (21754-21882, 25862-25866, 26320, 27423, 28498, 28574, 13680, 13682, 15133, 15134) | No: needs Sony firmware modules we don't have |
| Per-GPU baseline sweep failures | ~20 reports | Mostly already fixed: agc_driver_store_over_untracked (in 14 reports) was fixed by 22764, merged 27 Nov; reports predate it. Many repeats are environment skips |
| **Waterfall loops over per-lane T# (recompiler aborts "GetImageResource dword 0 is not a valid runtime value")** | **RE4 7345, PPSA01859 28515 (on main 483b81fb5a4), 6191, 15780 (perf fallback); possibly 2715, 7459, 21586** | **Yes: recompiler, testable on lavapipe; GTX 1050 for NVIDIA** |
| Giant compute shader compile | ~8 | Partly; many PRs in flight |
| CPU submission cost | ~15 | ~100 PRs in flight |
| macOS | ~8 | No Mac |

Waterfall status: first landed as f234476b2, reverted in 353094a25 (14 Oct) because agc_driver_waterfall_images failed SPIR-V validation (VUID-StandaloneSpirv-DerivativeGroupQuadsKHR-10151). Two open PRs with the same title, neither merged after weeks: 6488 (Oct) and 21776 (Nov). Next: fetch both (refs/pull/N/head), find why each is stuck (conflicts, the VUID, review), test them against the issue chains (7345 ReadFirstLane over an interpolated-offset load; 28515 ReadLane/FindILsb loop). Help land one; no third competing PR unless both are dead.

## Update 4 Dec: the "not a valid runtime value" family, issue by issue (288 open issues; 15 mention it)
| Issue | Title | Shape / status | Capture |
|---|---|---|---|
| 28515 | PPSA01859 | lane-table waterfall; in-game with 21776 + our 2 commits | yes (eudaryon) |
| 7345 | RE4 PPSA07412 | ReadFirstLane over a buffer-loaded T#; untested on 21776 | offered 18 Oct, never asked (page ticket) |
| 21176 (discussion) | Watch Dogs: Legion PPSA01487 | nested waterfall at pc 0x7a08 still fails with our commits | yes (Pinos4uro) |
| 7345 (comment 2, MuteRex, 21 Oct) | RE2 PPSA04288 | same refusal in a compute shader using ReadLane; untested on 21776 | none |
| 2715 | Ghost of Yotei | T# index read from another buffer; last report 18 Oct | withheld |
| 6191 | R&C, Spider-Man, GT7 (Guardians fixed by 8991) | pointer -> pointer -> T# chains; many PRs tried | withheld |
| 7459 | Ghostrunner (SF6 passes) | pointer-keyed column; 8939 gets past it | not posted |
| 21586 | GoW Ragnarok | fixed by 23778 (in main); now a slow dispatch | n/a |
| 27758, 27914 | GTA VI PPSA38500 | sampler side; image refusals 0 | not shared |
Mentions only: 3751, 5166, 5951, 6006, 7203, 13538, 27759.
Conclusion: of this family, only Watch Dogs has a capture and is still stopped by a shape next to ours.

## Updates 3 Dec
- GPU waits and deadlocks (row 4): 28461 (GT7) was fixed by 28465 on 2 Dec. The rest are title-specific and need the title.
- 27015 (row 7) closed: the NaN repair is about 7% of that module.

## Ranked by impact (2 Dec)
Impact = titles affected x severity (stops > wrong output > slow) x GPUs affected. Clusters group issues with one root cause; counts are from issue texts, so they are lower bounds. "Claimed" = open upstream PRs on the mechanism.

| # | Cluster | Titles (issues) | Severity | GPUs | Claimed |
|---|---|---|---|---|---|
| 1 | Recompiler cannot resolve an image/buffer descriptor ("GetImageResource dword 0 is not a valid runtime value", T# chains) | RE4 7345, PPSA01859 28515 (on main 483b81fb5a4, 1 Dec), Stray 5879, Ghost of Yotei 2715, 6191, 11469, 7459 | aborts the title | all | ~30 open PRs (16472, 16631, 18106, 18107, 21745, 21763, 26797, 28242, 28483, 6488 ...) |
| 2 | Giant compute shaders: compile time or memory stops the title | Mafia 12089, Coral Island (12089), FSR4 6118, R&C 13538, Jedi 25019/24525, ProsperoAI 6742; 14160 | stops (watchdog, OOM, device lost) | AMD, NVIDIA, Mesa | many (28469, 24523, 28410, 28414, 20519, 28476, 28296, 24906, 28376, 5925); ours: fork PR 5, 6, Mesa patch |
| 3 | CPU-side draw/dispatch submission cost | RDR 5345, Stray 24302, GTA V 6754, Guardians 10441, Planet Zoo 17221, A.I.L.A 11205, Code Violet 6257, 7895 and ~10 more | slow (1.7-5 FPS) | all | ~100 open PRs |
| 4 | GPU sync: label waits, deadlocks | Kena 6558, XPSemu 5437, Demon's Souls 7203, GT7 28461, PPSA38500 27914, Doom 3 8648 | hangs | all | per issue |
| 5 | Device lost / GPU hang | Ghostrunner, Astro Bot, Onimusha, ReKHCoM, Demon's Souls, Madden, Mafia 28398 | stops | vendor-specific | needs title + hardware |
| 6 | Unsupported render paths (MSAA, depth, metadata, layered) | ~11 issues, 1-2 titles each | stops | all | many |
| 7 | f16 NaN repair size (27015) | Super Meat Boy 3D | slow (~13 ms x2) | where the probe emulates | none |

Reading: our earlier pick (row 7) is unclaimed but low impact. Rows 1-3 have the most impact and are crowded, so what we can add there is mostly leverage: tests that show which open PR fixes which failing title, re-measurement, and root causes (as with 13538).

## Earlier pick (now row 7): f16 NaN repair elimination (issue 27015, Super Meat Boy 3D)
- Two compute programs take ~13 ms GPU each per frame on an RX 6700 XT; one is 13,508 code words, 867,946 SPIR-V words. IR grows ~30x at translation; ~8 IR ops of f16 NaN repair per lane per f16 result (and 0x7fff, ugt 0x7c00, select 0xfe00 / input NaN).
- Applies on devices whose startup probe reports "f16 to f32 NaN results: emulated".
- On main, `NanPayloadEliminator` handles only f32 (0x7f800000 patterns); f16 repairs come from Translation/src/FloatInstructions.cpp and ConvertInstructions.cpp. `NanFlagPruner` knows f16 lanes for flags only.
- No open PR names the pass or f16 NaN repair elimination. Overlap risk: many open f16 NaN *correctness* PRs (25767, 28058, 19505, 20686, 27972, 27965) touch the same emitters; a size change must keep their semantics.
- The issue's .req is offered, not attached. Plan: synthetic program of v_pk_fma/add/mul/max_f16 chains, count IR and SPIR-V words on main, then an observability rule for f16 like the f32 one; lavapipe correctness; ask the PC session for NVIDIA correctness.

## Same class, crowded or in flight
- 12089 Mafia: 873k-word compute pipeline, 37 s on AMD; Unreal's 120 s watchdog ends the title. Size is table-image ImageWrite per-mode switches (1.36 M words for 28 writes). In flight: 28469 (shrink image table reads), 24523, 28410, 28414, 20519 (bindless image heap), 28476 (compile limit by free memory). Merged 23351 holds the guest clock while a queue waits for a compute build, which may already cover the watchdog.
- 14160: second descriptor specialization of 0.8-2.8 M-word programs, 295-309 s. In flight: 28296, 28295, 28390, 28387.
- 24525 Jedi Survivor table-call linking: 24906 and 28376 (run-time callee linking). 28376 may change the table-call shape our 13538 measurements use: re-measure PR 5 if it merges.
- 6118 FSR4 showcase compile: 5925 (compile pool) open.

## Crowded title threads (skip)
- PPSA38500 (27759: 213 comments; 27914: 152; 27830; 27884; 27758; 28085).
- GT7 layered depth (13219): 24083, 7256.

## Other notes
- Per-GPU "full baseline sweep" issues are a community practice; Pascal is already covered (Quadro P3200, 26284).
