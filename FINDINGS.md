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

**Nesting in our programs grows with the callee count.** The maximum depth of `main` is 10, 16 and 24 at 4, 8 and 16 callees, and callee k sits about k levels deep. The nesting comes from `LinkCalls`' compare chain: each guard is `if (phi(..., true))`. There is no early return in these programs; that is a different source of depth than Tamalero's early returns (average store depth 159, or 38 without them).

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
