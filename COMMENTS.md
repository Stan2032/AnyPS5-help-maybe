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
