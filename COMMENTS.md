# Comments for Stan

Every comment has one target link and a status. Before it goes to Stan, re-read the live page and recheck every number against FINDINGS.md.

Statuses: **drafting** (still being measured or worded), **ready** (checked and ready to post), **posted**, **dropped**.

---

## 1. #22944: RADV numbers — posted 2026-11-30
https://github.com/boykopovar/AnyPS5/pull/22944

- **What it covers.** Our numbers were taken at head ac8141c76cc. The head has since moved to 6c246d9, after CodeRabbit's minor points.
- **Possible follow-up**, only if one of these happens:
  - remeasuring 6c246d9 changes the numbers;
  - someone asks.
- **Plan.** Nothing to remeasure: 6c246d9 changed only two test files (SampleBitDescriptor.cpp, F64LdexpDirectedRounding.cpp), so its shaders are the same as at ac8141c (checked 2026-12-01).

---

## 2. #13538: which helper loop costs RADV the most after copy_prop_vars — ready for review (2026-12-01)
https://github.com/boykopovar/AnyPS5/issues/13538

Checked against the live thread on 2026-12-01:
- The real OOM is in `nir_opt_copy_prop_vars`, which runs before any unrolling, so DontUnroll cannot touch it.
- hugodearaujo (Nov 10): DontUnroll on the one-pass loop with FAULT_DEFER took 837 s down to 172 s, with the peak almost unchanged (12.0 to 11.7 GiB).
- Tamalero (Nov 4): "what remains is simply the number of inlined lookups."
- Nobody has mentioned `note_bda_write` or #22944 in the thread.
- `note_bda_write` has been upstream since Oct 10, so the reported shaders have it.

```markdown
Which BDA helper loop costs RADV the most once a program gets past `nir_opt_copy_prop_vars`. These are compile-only numbers: RADV (Mesa 25.2.8, ACO) through Mesa's amdgpu drm-shim as navi21, so no AMD GPU and no title, with the shader cache off. The programs are synthetic table calls: the `SplitTableCallRun` caller linked to N gfx1013 callees, each with 8 `global_load_dword` and 8 `global_store_dword`, recompiled by `main` 76d0a4a7dcd. Unlike the Ratchet shader, they get through `copy_prop_vars` in about a second. Their time goes later, into NIR's loop unrolling, and their peak into ACO's spiller. So this is about the cost that remains after the switches that get past `copy_prop_vars`, not about that OOM.

Peak memory with one loop at a time marked `DontUnroll`:

| loop marked `DontUnroll` | 8 callees | 16 callees |
|---|---|---|
| none (`main`) | 1,251 MiB | 5,402 MiB |
| `note_bda_write`'s probe loop | 749 MiB | 2,882 MiB |
| store-page probe | 1,217 MiB | 5,334 MiB |
| binary search in the lookup | 1,251 MiB | 5,402 MiB |

The note loop is bounded by the constant `WrittenPageProbes` (8). So NIR unrolls its body, four atomics and nested branches, eight times at every note site, and `main` has two note sites per 32-bit store. In the same runs, pipeline creation took 15 s instead of 27 s at 8 callees, and 57 s instead of 97 s at 16 callees.

In an earlier run (`main`: 5,446 MiB at 16 callees), marking only the lookup's one-pass loop gave 5,040 MiB and 51 s down to 40 s. That matches hugodearaujo's result: much less time, about the same peak. Marking all four lookup loops gave 2,733 MiB, so the note loop is nearly all of the memory. Marking the one-pass loop also crashes lavapipe. lavapipe loads through a lane-uniform address even in a branch no lane takes, so the null pointer of an unmapped page segfaults it. With only the note loop marked, lavapipe gives the same output and stored-memory hashes as `main`.

#22944 removes this loop and gets a similar result (2,533 MiB at 16 callees). Until it lands, `DontUnroll` on that one `OpLoopMerge` gives most of the same memory saving. Together with one write lookup per 32-bit store (Stan2032/AnyPS5-help-maybe#5), it reaches 2,113 MiB.

Not measured: real hardware, NVIDIA, AMD's own driver, any title, and the runtime cost of keeping the loop. The tools are at https://github.com/Stan2032/AnyPS5-help-maybe/tree/bench/compute-shader-cost/bench/compute-shader-cost.

AI-assisted: yes.
```

Before Stan posts:
- re-read the live thread;
- if the GTX 1050 results are in, add them as one line.
- Open question: is the "Until it lands" sentence a suggestion Stan is comfortable making, given that #22944 is someone else's PR?

---

## 3. Mesa: lavapipe does an unmasked scalar load for a uniform global address — candidate
Target: https://gitlab.freedesktop.org/mesa/mesa/-/issues (Stan would file it; Claude cannot).

- **Needs** a minimal SPIR-V repro, small enough to attach, and a check against current Mesa `main`. Our evidence so far is from 25.2.8.
- **Why it matters.** It is the reason AnyPS5 cannot mark the outer BDA lookup loop DontUnroll, and probably why its GPU-only BDA fault tests skip on CPU.

---

## 4. Mesa issue: RADV's first copy_prop_vars after inlining is quadratic in inlined temporaries — drafting (2026-12-01)
Target: https://gitlab.freedesktop.org/mesa/mesa/-/issues (Stan files it; Claude cannot reach GitLab's web UI).

**Status:** waiting on the lavapipe execution check of the reorder (same NIR pass order, run with AnyPS5's output-hash checks). Then Stan decides: an issue, or an MR with the patch.

```markdown
### RADV: first nir_opt_copy_prop_vars after nir_inline_functions grows quadratically with the inlined function temporaries

**Summary.** For SPIR-V modules that call small helper functions thousands of times, the `nir_opt_copy_prop_vars` call right after `nir_inline_functions` in `radv_shader_spirv_to_nir` grows faster than quadratically with module size. Lowering each function's temporaries to SSA before inlining (one `nir_lower_vars_to_ssa` between `nir_lower_returns` and `nir_inline_functions`) cuts that pass's memory by 18x on the case below.

**Why it grows.** `spirv_to_nir` creates function temporaries for every `OpPhi` (`phi`), two for every loop (`loop_break`, `loop_continue`) and the return values (`return_tmp`). Inlining copies them into the caller once per call. `copy_prop_vars_cf_node` then clones the `copies` hash table at every if and loop (`clone_copies`), and that table holds an entry for every variable written so far. These temporaries are never killed, so the cloned entries grow as (if/loop nodes) x (inlined temporaries). Both grow with the number of inlined calls.

**Case.** Compute shaders from a PS5 emulator (AnyPS5), where every guest memory access calls bounds-checking helpers marked `DontInline`: 1,500 to 7,000 call sites in real titles, with modules of 1.5 to 7 M words. Real titles reach more than 16 GB in this pass (Mesa 25.2.8 and 26.2.6). Below is a synthetic module of the same shape (N callees, each with 8 loads and 8 stores through these helpers), on Mesa main 2f052e90, RADV via `amdgpu_noop_drm_shim` as navi21, with the shader cache off.

| N | temps after inlining | if/loop clones | cloned table entries | first copy_prop_vars |
|---|---|---|---|---|
| 4 | 3,278 | 8k | 0.5M | 0.2 s, +100 MiB |
| 8 | 6,689 | 16k | 2.0M | 0.5 s, +277 MiB |
| 16 | 13,209 | 31k | 10.1M | 2.7 s, +1,271 MiB |

(Temp and clone counts come from 25.2.8 with counters added; timings come from main.)

With `nir_lower_vars_to_ssa` before `nir_inline_functions`, at N = 16 on main: 0.29 s and +69 MiB, against 2.69 s and +1,271 MiB. Whole pipeline: 2,587 MiB peak against 3,108, at the same time (65 s against 64 s). On 25.2.8, the cloned entries go from 10.1M to 0.145M.

**Checks.**
- A `debugoptimized` build of main with `b_ndebug=false` compiles every test module with the reorder, with no validation failure.
- The final code differs slightly (+0.2% instructions, mostly register numbering).
- [lavapipe execution check: TBD]

No other driver runs `nir_lower_vars_to_ssa` before inlining; `vk_nir.c`, Intel and GL have the same order. So the change may suit the common path too.

Patch (main):
(radv-ssa-before-inline.patch)

Reproducer: the SPIR-V modules and a standalone pipeline-creation tool are at https://github.com/Stan2032/AnyPS5-help-maybe/tree/bench/compute-shader-cost/bench/compute-shader-cost.

AI-assisted: yes.
```
