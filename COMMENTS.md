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

## 2. #13538: what makes the first copy_prop_vars quadratic, and a three-line RADV change — ready for review (2026-12-01)
https://github.com/boykopovar/AnyPS5/issues/13538

Supersedes the earlier note-loop draft, which is now one line at the end. Every number below is in FINDINGS.md.

Checked against the thread on 2026-12-01:
- **The OOM stage.** The real OOM is in the first copy_prop_vars after inlining (issue body: nir_compare_deref_paths under copy_prop_vars_cf_node on 25.2.8, gather_vars_written on 26.2.6). Heaptrack put gather_vars_written at 4.46 GB.
- **Nesting.** Tamalero measured an average store nesting of 159.
- **Nobody has looked at the pass order** (SSA before inlining) or at clone_copies.

```markdown
Why the first `nir_opt_copy_prop_vars` after inlining blows up, and a three-line RADV change that cuts its memory by 18x on a synthetic module. This is compile-only: RADV built from Mesa main 2f052e90 (and 25.2.8), through Mesa's amdgpu drm-shim as navi21, with the shader cache off. The module is a synthetic table call with N callees, each with 8 `global_load_dword` and 8 `global_store_dword`, recompiled by AnyPS5 `main`. It is not a title.

I added counters to the pass. Most of its memory goes to `clone_copies`. At every if and every loop, it clones a hash table with one entry per variable written so far. `spirv_to_nir` creates its own temporaries for every `OpPhi`, two for every loop (`loop_break`, `loop_continue`) and one for each return value, and they never leave that table. Inlining copies them once per helper call. So the cloned entries grow as (ifs and loops) x (inlined temporaries), and both grow with the number of BDA helper calls:

| callees | temporaries after inlining (25.2.8) | cloned table entries (25.2.8) | first copy_prop_vars (Mesa main) |
|---|---|---|---|
| 8 | 6,689 | 2.0M | 0.51 s, +277 MiB |
| 16 | 13,209 | 10.1M | 2.69 s, +1,271 MiB |

Lowering each function to SSA before inlining removes the temporaries before they are copied. That is one `NIR_PASS(_, nir, nir_lower_vars_to_ssa);` between `nir_lower_returns` and `nir_inline_functions` in `radv_shader_spirv_to_nir`. At 16 callees it gives 0.29 s and +69 MiB, against 2.69 s and +1,271 MiB. The whole pipeline peaks at 2,587 MiB instead of 3,108, at the same time.

The per-if write sets from `gather_vars_written` (the top allocator in the heaptrack earlier in this thread) shrink less: by 43% here. In a GLSL test with deep else-if nesting, the pass's memory drops 2.8x. The titles nest about 159 levels deep, so I'd expect their gain to fall somewhere between 2.8x and 18x. I can't measure it without the shaders.

Checks:
- A Mesa main build with assertions and NIR validation on compiles the 1- and 4-callee modules and the GLSL test with the reorder.
- lavapipe built with the same reorder in `vk_nir.c` gives the same output and stored-memory hashes as without it, and the same results on AnyPS5's BDA and table-call tests (246 of 248; the 2 failures are known on `main`).
- The final RADV code differs by +0.2% instructions, mostly register numbering.

Could someone who reproduces the OOM try the patch on the real module? It is `mesa/radv-ssa-before-inline-main.patch` in the folder below, which also has the counter patch for 25.2.8. If it holds on a title, it belongs in Mesa, and I'll file it there.

On the AnyPS5 side, fewer helper calls per store also shrink this stage: one write lookup per 32-bit store (Stan2032/AnyPS5-help-maybe#5) cuts it from +1,417 to +1,077 MiB (−24%) on 25.2.8. Later in the pipeline, marking `note_bda_write`'s 8-probe loop `DontUnroll` cuts RADV's overall peak from 5,402 to 2,882 MiB on 25.2.8. That helps only once copy_prop_vars is passed.

Tools and patches: https://github.com/Stan2032/AnyPS5-help-maybe/tree/bench/compute-shader-cost/bench/compute-shader-cost

AI-assisted: yes.
```

Before Stan posts:
- Re-read the thread.
- Optionally add the GTX 1050 kit results as one line. They don't affect this finding: NVIDIA's compiler is not Mesa.

---

## 3. Mesa: lavapipe does an unmasked scalar load for a uniform global address — candidate
Target: https://gitlab.freedesktop.org/mesa/mesa/-/issues (Stan would file it; Claude cannot).

- **Needs** a minimal SPIR-V repro, small enough to attach, and a check against current Mesa `main`. Our evidence so far is from 25.2.8.
- **Why it matters.** It is the reason AnyPS5 cannot mark the outer BDA lookup loop DontUnroll, and probably why its GPU-only BDA fault tests skip on CPU.

---

## 4. Mesa issue: RADV's first copy_prop_vars after inlining is quadratic in inlined temporaries — drafting (2026-12-01)
Target: https://gitlab.freedesktop.org/mesa/mesa/-/issues (Stan files it; Claude cannot reach GitLab's web UI).

**Status:** checks done. Best order: post comment 2 first, so people who have the titles can test on real shaders, then file this issue with their result.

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
- A `debugoptimized` build of main with `b_ndebug=false` (NIR validation on) compiles the 1- and 4-callee modules and a GLSL test with the reorder, with no validation failure.
- The final code differs slightly (+0.2% instructions, mostly register numbering).
- lavapipe built with the same reorder in `vk_nir.c` gives the same output and stored-memory hashes in AnyPS5's checks, and the same ctest results (246 of 248, with 2 failures known on AnyPS5 main).
- The per-if/loop write sets from `gather_vars_written` shrink 43% (16 callees: 816k to 468k entries). In a GLSL test with deep else-if nesting the pass's memory drops 2.8x (+257 to +93 MiB).

No other driver runs `nir_lower_vars_to_ssa` before inlining; `vk_nir.c`, Intel and GL have the same order. So the change may suit the common path too.

Patch (main):
(radv-ssa-before-inline.patch)

Reproducer: the SPIR-V modules and a standalone pipeline-creation tool are at https://github.com/Stan2032/AnyPS5-help-maybe/tree/bench/compute-shader-cost/bench/compute-shader-cost.

AI-assisted: yes.
```
