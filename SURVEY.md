# Upstream survey (2026-12-02, main fc294cbbb53)

292 open issues; 163 mention a title (PPSA/CUSA). Ranked by activity; checked for open PRs with search/issues. Refresh this before each new pick.

## Picked: f16 NaN repair elimination (issue 27015, Super Meat Boy 3D)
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
