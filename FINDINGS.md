# Findings

All numbers come from the scripts on `bench/compute-shader-cost`. Configs are written N_K_S: N callees, K `global_load_dword` per callee, a `global_store_dword` after every S-th load (16_8_1 = 16 callees, 8 loads + 8 stores each; 16_8_2 = 8 loads + 4 stores). RADV runs leave spec constants (StorePages is 8239) at their module defaults. Time varies by up to about 2x on this shared machine (the same module took 10.9 s and 26.8 s); peak RSS moves by about 3% (1,250 vs 1,295 MiB).

## #13538: what RADV spends on BDA-heavy programs
- **Setup.** RADV, Mesa 25.2.8 / ACO, through `amdgpu_noop_drm_shim` (navi21 and gfx1201). `MESA_SHADER_CACHE_DISABLE=true`.
- **Where 16_8_1 on `main` spends its ~62 s:**

  | Time | Stage |
  |---|---|
  | ~1 s | NIR `copy_prop_vars` (to 1.5 GB) |
  | 7–27 s | `loop_prepare_for_unroll` → `nir_rematerialize_derefs_in_use_blocks` |
  | 33–39 s | `opt_dead_cf`, `repair_ssa`, `opt_move` |
  | 46–62 s | ACO spill + `live_var_analysis` (std::map live sets), peak 5.4 GB |

  Massif puts the peak in `aco::live_var_analysis`/`compute_live_out` under `aco::spill`.
- **Caveat.** Tamalero's real titles die in NIR `copy_prop_vars`, not ACO. So the synthetic programs reproduce the growth, not the exact failure stage.
- **Peak memory grows faster than linearly with the callee count.** The lookup chain is about 60% of the instructions.

## Results (RADV navi21 unless noted)
| Change | 16_8_1 | 8_8_1 | Notes |
|---|---|---|---|
| `main` | 51–95 s, 5,446 MiB | 10.9–21 s, 1,295 MiB | |
| PR #5 (one write lookup per 32-bit store) | 31–41 s, 3,391 MiB | 6.8 s, 862 MiB | gfx1201 is similar. Driver-inlined size −22%. Hashes match. |
| #22944 @ ac8141c | 33–43 s, 2,533 MiB | 6.9–10.5 s, 672 MiB | Inlined size only −2–3%. Hashes match. |
| #22944 + #5 | 28–31 s, 2,057 MiB | 5.1 s, 533 MiB | Passes `agc_driver_bda_device`. |
| V1: outer one-pass lookup loop DontUnroll | 40 s, 5,040 MiB | 9.6 s, 1,282 MiB | **Crashes lavapipe** |
| V2: all four lookup loops DontUnroll | 23 s, 2,733 MiB | 5.9 s, 762 MiB | **Crashes lavapipe** |
| u_note / u_search / u_page (one loop each) | see LOG 2026-12-01 | | All pass the lavapipe hashes |

The OpLoopMerge lines in `main`'s `SpirvBdaLookup.cpp` are 102 (store-page probe), 167 (outer one-pass loop), 223 (binary search) and 327 (`note_bda_write` probe).

## Lavapipe quirk (Mesa)
- **What happens.** `visit_load_global` in `lp_bld_nir_soa.c` emits an unmasked scalar load (`lp_build_pointer_get2`) when the address is uniform. A null pointer in a branch that no lane takes then segfaults.
- **What it breaks:**
  - `main`'s fault cases, which is likely why the GPU-only BDA tests skip on CPU;
  - the read-path loop variant;
  - V1 and V2.
- **Possible Mesa issue.** Not filed.

## Dropped
- **One lookup call site per span read.** The real implementation gave no gain. The −50% estimate came from stubs that made the code dead.

## NVIDIA constraints on `read_bda_span`
From #5022, #22774 and #27811: `load_bda_span` must stay a separate DontInline call at nesting depth 0.

## The OOM stage itself: the first `nir_opt_copy_prop_vars` call (2026-12-01)
Measured with Mesa 25.2.8 RADV, with timing, peak memory and write-set counters added around the pass (scratchpad patch `nir_opt_copy_prop_vars.c`; `COPYPROP_TRACE=1`).

**Scaling of the first call on `main` modules:**

| callees | temps | derefs | time | memory growth | if/loop nodes | write-set entries | entries per node |
|---|---|---|---|---|---|---|---|
| 4 | 3,278 | 36k | 0.2 s | +100 MiB | 4,118 | 130k | 31.5 |
| 8 | 6,689 | 72k | 0.6 s | +333 MiB | 8,304 | 312k | 37.6 |
| 16 | 13,209 | 142k | 3.1–3.8 s | +1,417 MiB | 16,496 | 816k | 49.5 |

Memory grows about as N^2.1.

**Where the temps come from:** none are AnyPS5 variables. They are `vtn`'s own:
- `loop_break` and `loop_continue`, one pair per SPIR-V loop, always;
- `phi`, one per OpPhi;
- `return` and `return_tmp`.

Inlining multiplies them by the number of helper copies.

**Cost model, from the Mesa code** (`gather_vars_written`): every if and loop node keeps a hash set of every deref written inside it, held for the whole pass. So the cost is about writes × nesting depth.

**Withdrawn: nesting from the compare chain.** The SPIR-V block order made call depth look like it grew one level per callee. An experiment where callees return directly to the call site, flattening that apparent depth, left NIR's write sets unchanged (129,816 against 129,822 entries). So this nesting is not the driver in AnyPS5's modules. Tamalero's early-return depth (average store depth 159, or 38 without early returns) is a separate matter.

**The actual quadratic is the `clone_copies` hash tables.** At every if and loop, the pass clones a table with one entry per variable written so far, and vtn's temps never leave it.

| callees | if/loop clones | cloned table entries |
|---|---|---|
| 4 | 8k | 0.5M |
| 8 | 16k | 2.0M |
| 16 | 31k | 10.1M |

The `arr` part stays at 6 MiB or less.

**Test: lower each helper to SSA before inlining** (patched RADV 25.2.8; `nir_lower_vars_to_ssa` after `nir_lower_returns`, before `nir_inline_functions`). At 16 callees:

| | stock | SSA before inlining |
|---|---|---|
| cloned entries | 10.1M | 0.145M |
| first copy_prop call | 3.4 s, +1,417 MiB | 0.96 s, +135 MiB |
| whole pipeline, 8 callees | 18.1 s, 1,254 MiB | 15.9 s, 1,244 MiB |

The whole pipeline barely changes because these synthetic programs peak later, in ACO.
- No Mesa driver lowers to SSA before inlining. The `vk_nir.c` runtime, Intel, GL and DXIL all go `lower_returns` → `inline_functions`.
- Mesa `main` (2f052e90, 2026-12-01) still runs copy_prop_vars right after inlining. Its `nir_opt_copy_prop_vars.c` was reworked in 2026: storage reuse (Aug 6), "use temporary deref paths for alias invalidation" (Nov 16), and "don't create a copies array just to kill nothing" (Nov 16).
- Mesa `main` itself (2f052e90, built here with libdrm 2.4.133 in a private prefix), 16 callees:

  | | stock | SSA before inlining |
  |---|---|---|
  | first copy_prop | 2.69 s, +1,271 MiB | 0.29 s, +69 MiB |
  | whole pipeline | 64.2 s, 3,108 MiB | 65.1 s, 2,587 MiB |

  At 8 callees: first copy_prop 0.51 s, +277 MiB stock, against 0.10 s, +32 MiB; whole-pipeline peak 644 against 637 MiB. The pass's 2026 rework did not remove the quadratic.
- Mesa `main` cut the later (ACO) peak a lot compared with 25.2.8 (5,405 to 3,108 MiB at 16 callees). So on current Mesa the copy_prop stage is a bigger share of the total.
- 25.2.8 whole pipeline at 16 callees: 79.6 s, 5,405 MiB stock against 80.2 s, 4,673 MiB with SSA before inlining.
- The patch is `scratchpad/radv-ssa-before-inline.patch`: one `NIR_PASS(_, nir, nir_lower_vars_to_ssa)` between `nir_lower_returns` and `nir_inline_functions`.

**Micro-benchmark** (GLSL, 256 branches, each calling an inlined helper with a loop and an early return; same instruction, deref and temp counts in both shapes):

| | else-if chain | sequential ifs |
|---|---|---|
| copy_prop first call | 488 ms, +257 MiB | 28 ms, +18 MiB |
| write-set entries | 962,688 | 16,128 |
| whole pipeline | 10.8 s | 4.5 s |

**First copy_prop call at 16 callees, by variant:**

| variant | memory growth |
|---|---|
| `main` | +1,417 MiB |
| PR #5 | +1,077 MiB (−24%) |
| #22944 | +1,263 MiB (−11%) |
| #22944 + PR #5 | +1,000 MiB (−29%) |
| DontUnroll on the note loop | no change (expected: unrolling comes later) |

**Real tables are larger.** GT7 has 163 targets (Café) and 310 (Garage), and Ratchet 74 (64 linked). If depth keeps growing one level per callee, the chain's share grows far beyond our 16-callee case. That is extrapolation; it needs a depth count on a real module.

**Upstream work in the same area** (checked 2026-12-01):
- #28376 and #24906: run-time callee addresses. Both keep the compare chain.
- #28279, #28280 and #28289 (Remi-Bon): the opt-in split path (`APS5_SPLIT_TABLE_CALLS`), which builds one pipeline per callee and so avoids the chain.
- Nobody changes the chain's nesting.

## AnyPS5-side workaround: inline the helpers before the driver sees the module (2026-12-01)
RADV runs that first `copy_prop_vars` only when `nir_inline_functions` makes progress. A module with no `OpFunctionCall` skips it.

**Method:** clear `DontInline`, then `spirv-opt --merge-return --inline-entry-points-exhaustive --eliminate-dead-functions`. `--merge-return` is needed: without it, `read_bda_span_stop` stays as 128 calls and nothing improves (+1,271 MiB, as with stock).

**Results at 16 callees:**

| Mesa | stock | pre-inlined |
|---|---|---|
| main 2f052e90 | 2.69 s, +1,271 MiB in copy_prop; 3,108 MiB, 64 s | 0.22 s, +12 MiB; 2,619 MiB, 67 s |
| 25.2.8 | 4.5 s, +1,416 MiB; 5,402 MiB, 88 s | 0.41 s, +79 MiB; 4,660 MiB, 102 s |

So it matches the Mesa reorder (25.2.8: 4,673 MiB; main: 2,587 MiB) on unmodified drivers.

**Costs:**
- The module is 20x bigger (70,839 to 1,399,444 words).
- spirv-opt takes 1.3 s and 204 MiB at 16 callees, growing linearly.
- Pipeline creation is 5–16% slower.

**Correctness:** lavapipe output and memory hashes are identical to stock at 1_8_1 and 4_8_1 (harness with `BENCH_SPIRV_IN`).

**Already in AnyPS5:** `APS5_SPIRV_OPT=full` (`SpirvOptimizer.cpp`) runs merge-return + inline-exhaustive + the full pipeline, but only in builds with `ANYPS5_ENABLE_SPIRV_TOOLS=ON` (OFF by default). The code comment says the default leaves inlining to the driver because inlining costs ~10x size and ~20x optimizer time. The question is whether `full` (or an inline-only mode for Mesa drivers) avoids the OOM on a real title: measuring with an ON build next.

## NVIDIA GTX 1050 (Stan's PC, Windows 11 Insider build 26220, 2026-12-01): first hardware-driver numbers
`pipeline_cost.exe` kit, 4 runs each (2 rounds, alternating order), with a cache-busting nonce. Raw data: data/gtx1050-results-2026-12-01.txt. Driver 582.67, Vulkan 1.4.312 (both read by pipeline_cost in run 2).

**Median `vkCreateComputePipelines` time and peak RSS:**

| | 4 callees | 8 callees |
|---|---|---|
| main | 615 ms, 90 MiB | 1,428 ms, 131 MiB |
| PR #5 | 214 ms (x0.35), 71 MiB | 383 ms (x0.27), 81 MiB |
| #22944 (ac8141c) | 255 ms (x0.41), 72 MiB | 500 ms (x0.35), 85 MiB |
| note-loop DontUnroll | 565 ms (x0.92), 91 MiB | 1,436 ms (x1.01), 130 MiB |
| pre-inlined (no calls) | 18.4 s (x29.9), 727 MiB | 61.7 s (x43.2), 2,312 MiB |

**Takeaways:**
- On NVIDIA, PR #5 is the biggest win measured so far, and the ratio grows with size. This fits #6706 (NVIDIA time tracks the number of calls).
- Pre-inlining is catastrophic on NVIDIA, so fork PR 6 must stay Mesa-only.
- DontUnroll on the note loop does nothing on NVIDIA.
- Spread between runs is small: ±10% for main, ±5% for the others.

**Run 2** (data/gtx1050-results2-2026-12-01.txt). Same kit, plus 16 callees and #22944 + PR #5. Median of 4:

| callees | main | PR #5 | #22944 | #22944 + #5 |
|---|---|---|---|---|
| 4 | 581 ms, 91 MiB | 216 ms (2.7x), 71 | 257 ms (2.3x), 72 | 214 ms, 71 |
| 8 | 1,584 ms, 132 MiB | 388 ms (4.1x), 81 | 507 ms (3.1x), 86 | 396 ms, 80 |
| 16 | 5,932 ms, 234 MiB | 895 ms (6.6x), 103 | 1,389 ms (4.3x), 114 | 910 ms, 101 |

- On NVIDIA, main's time grows about 2.7x and then 3.7x per doubling of callees; PR #5's grows about 1.8x and then 2.3x. So PR #5's advantage grows with size.
- #22944 + #5 measures the same as #5 alone.

**Run 3** (data/gtx1050-results3-2026-12-01.txt): which helpers' calls NVIDIA pays for. PR #5 modules with one helper inlined at a time (spirv-opt; lavapipe hashes identical). Noisy (±25%) because the local session's GPU tests probably ran at the same time. Medians:

| | 8 callees | 16 callees | main fn words / calls in main (16) |
|---|---|---|---|
| PR #5 as emitted | 596 ms | 1,525 ms | 51,262 / 512 |
| merge-return only | 564 | 1,758 | ~same |
| record_bda_fault inlined | 2,670 | 7,231 | 88,126 / 256 |
| write_bda_bytes inlined | 3,435 | 8,963 | 115,262 / 512 |
| read_bda_span_stop inlined | 2,357 | 6,765 | 119,614 / 1,024 |

**Reading, with run 2:**
- Inlining any helper makes NVIDIA 4–6x slower, even the one that halves the call count. So the call count is not the cost.
- Main-function size alone is not it either: #22944's main is the same size as upstream's (60,734 vs 61,378 words, 3,809 blocks each) yet compiles 4.3x faster.
- What #22944 and PR #5 remove are the 128 `note_bda_write` call sites (a loop with atomics), plus PR #5's 128 `get_bda_write_pointer` sites. Every slow variant puts atomic code into main.
- Working hypothesis, black-box only: NVIDIA's cost follows how much atomic, memory-writing helper code main reaches, inline or through those calls.
- **Practical rule:** on NVIDIA keep the helpers out of line, and cut per-store lookup and note sites, which is what PR #5 and #22944 do. Never pre-inline there.
