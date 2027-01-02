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

## 2. #13538: a one-line RADV change that removes the copy_prop_vars blow-up — POSTED 2026-12-01 by Stan (comment 7311086629, the version before the Tamalero hand-off line). Watch for replies.
https://github.com/boykopovar/AnyPS5/issues/13538

Checked live on 2026-12-01:
- The last real comment on #13538 is gccody's (Nov 30).
- Mesa 16737 (Tamalero's) has replies from danielalvarez8607 (Nov 11, ANV with the same symptom) and from hakzsam (today: "re-test main since !46213 landed").

```markdown
A re-test on Mesa main, and a one-line RADV change that removes the `nir_opt_copy_prop_vars` blow-up on Tamalero's reproducer from the Mesa issue (https://gitlab.freedesktop.org/mesa/mesa/-/work_items/16737). That issue already has the diagnosis. Today a RADV developer asked there for a re-test on main now that !46213 has landed, so here it is.

Setup: Mesa main 2f052e90 (2026-12-01, includes !46213), RADV through the amdgpu drm-shim as navi21, release build, shader cache off. Files: `nested-400x160-0calls` and `-1call` from the Mesa issue.

| | peak RSS | pipeline creation | first copy_prop_vars after inlining |
|---|---|---|---|
| 0 calls | 949 MiB | 6.7 s | no inlining |
| 1 call, main | 1,776 MiB | 22.1 s | 16.0 s, +1,415 MiB |
| 1 call, main + `nir_lower_vars_to_ssa` before `nir_inline_functions` | 949 MiB | 6.6 s | 0.09 s, +0 MiB |

!46213 brings the 1-call case down from the 7.7 GB reported in the Mesa issue. But one inlined call still doubles the memory and triples the time, and all of it is in that one pass. Running `nir_lower_vars_to_ssa` between `nir_lower_returns` and `nir_inline_functions` in `radv_shader_spirv_to_nir` makes the 1-call file cost the same as the 0-call file.

Why it works: `spirv_to_nir` turns every `OpPhi`, every loop's break/continue flag and every return value into a function temporary, and inlining copies them into the caller. `copy_prop_vars` runs before `lower_vars_to_ssa`, so it tracks all of them: `gather_vars_written` records each temporary's stores at every nesting level, and `clone_copies` clones a table of every variable written so far at every if and loop. Lowering each function to SSA first removes the temporaries before they are copied.

The same holds on AnyPS5-shaped modules: a synthetic table call, 16 callees, each with 8 BDA loads and 8 stores. The first copy_prop_vars goes from 2.69 s and +1,271 MiB to 0.29 s and +69 MiB, and the pipeline peak from 3,108 to 2,587 MiB.

Checks:
- A Mesa main build with assertions and NIR validation on compiles the test shaders with the reorder.
- lavapipe built with the same reorder in `vk_nir.c` gives identical output and memory hashes, and the same results on AnyPS5's BDA and table-call tests (246 of 248; the 2 failures are known on `main`).

Not tested: a real title. That's the missing piece. Could someone who reproduces the OOM build Mesa with the change (`mesa/radv-ssa-before-inline-main.patch` in the folder below) and try the 0x1ac4 program? Tamalero, the re-test request on the Mesa issue was addressed to you, so these numbers and the patch are yours to pass on if they hold up. Mesa asks for comments there in the poster's own words, without AI-written text, so I won't post them there myself.

On the AnyPS5 side, fewer helper calls per store also shrink this pass: one write lookup per 32-bit store (Stan2032/AnyPS5-help-maybe#5) cuts it by 24% on 25.2.8.

Tools, patches and the counter patch for copy_prop_vars: https://github.com/Stan2032/AnyPS5-help-maybe/tree/bench/compute-shader-cost/bench/compute-shader-cost

AI-assisted: yes.
```

---

## 3. Mesa: lavapipe does an unmasked scalar load for a uniform global address — RESOLVED upstream in Mesa: 63b89856c9e "gallivm: don't deref a NULL buffer descriptor with an empty exec mask" (MR !42620, June 2026), in 26.2.x, not in 26.0.8/26.1.8 (found by our 6 Dec bisect for #28861). Was: candidate
Target: https://gitlab.freedesktop.org/mesa/mesa/-/issues (Stan would file it; Claude cannot).

- **Needs** a minimal SPIR-V repro, small enough to attach, and a check against current Mesa `main`. Our evidence so far is from 25.2.8.
- **Why it matters.** It is the reason AnyPS5 cannot mark the outer BDA lookup loop DontUnroll, and probably why its GPU-only BDA fault tests skip on CPU.

---

## 4. Mesa 16737 — DROPPED (Stan won't write GitLab comments, 2026-12-01). Comment 2 hands the result to Tamalero instead. Facts kept below for reference.
https://gitlab.freedesktop.org/mesa/mesa/-/work_items/16737

**Mesa policy** (`docs/submittingpatches.rst`): "AI shouldn't be used to generate code comments, commit messages, and Gitlab comments... all text should be their own words". `AGENTS.md` also says AI agents must not post comments or open merge requests. So no drafted text here: Stan writes it.

Facts he can use (all measured 2026-12-01):
- Mesa main 2f052e90 includes !46213. Tamalero's nested-400x160 files, RADV through the drm-shim (navi21), release, shader cache off:
  - 0 calls: 949 MiB, 6.7 s.
  - 1 call: 1,776 MiB, 22.1 s. The first copy_prop_vars after inlining takes 16.0 s and +1,415 MiB.
  - 1 call with `nir_lower_vars_to_ssa` added between `nir_lower_returns` and `nir_inline_functions` in `radv_shader_spirv_to_nir`: 949 MiB, 6.6 s (0.09 s, +0 MiB in that pass).
- So !46213 helped (Tamalero had 7.7 GB before it), but the 1-call case is still 2x the memory and 3x the time, all of it in that pass. The one-line reorder removes it.
- AnyPS5-shaped module, 16 callees: that pass goes from 2.69 s and +1,271 MiB to 0.29 s and +69 MiB; whole pipeline 3,108 to 2,587 MiB.
- Checks:
  - A debugoptimized build with `b_ndebug=false` (NIR validation on) compiles the test shaders.
  - lavapipe 25.2.8 with the same reorder in `vk_nir.c` gives identical results on an emulator's tests.
  - The RADV code differs by about +0.2% instructions.
- ANV (danielalvarez8607's case) uses the same order in brw/vk_nir. Untested.
- If Stan proposes the change as an MR, it is one line. Any commit needs `Assisted-by: LLM` (Mesa's rule), and the code comment should be his own or none.

---

## 5. #13538 follow-up: an AnyPS5-side way past the pass on current Mesa — POSTED 2026-12-01 by Stan (comment 7312094575). He posted the version that says "I haven't written one; this is the measurement"; that line is out of date since fork PR 6. Not worth a third comment on its own. Mention PR 6 only if someone replies or asks. The text below is the later draft, kept for reference.
https://github.com/boykopovar/AnyPS5/issues/13538

```markdown
A follow-up: on current Mesa, AnyPS5 can avoid that `copy_prop_vars` blow-up itself by inlining the helpers before the driver sees the module. RADV runs the first `copy_prop_vars` only when `nir_inline_functions` makes progress, so a module with no calls skips it.

`APS5_SPIRV_OPT=full` does not do this. SPIRV-Tools skips functions marked `DontInline` (9 of the 10 functions here), so at 16 callees 661 of the 804 calls remain, and the pass still grows by +1,344 MiB on Mesa main.

Clearing `DontInline` and then running `spirv-opt --merge-return --inline-entry-points-exhaustive --eliminate-dead-functions` leaves no calls. Same synthetic module as above (16 callees), RADV through the drm-shim:

| | Mesa main 2f052e90 | Mesa 25.2.8 |
|---|---|---|
| as emitted | 3,108 MiB, 64 s; first copy_prop_vars +1,271 MiB | 5,402 MiB, 88 s; +1,416 MiB |
| pre-inlined | 2,619 MiB, 67 s; +12 MiB | 4,660 MiB, 102 s; +79 MiB |

That is about what the one-line Mesa change gives, but on unmodified drivers. On lavapipe the pre-inlined module gives the same output and memory hashes as the emitted one (1 and 4 callees).

Costs:
- The module grows 20x (70,839 to 1,399,444 words).
- spirv-opt takes 1.3 s and 204 MiB at 16 callees, growing about linearly.
- Pipeline creation is 5–16% slower.

It needs a build with `ANYPS5_ENABLE_SPIRV_TOOLS=ON` (release builds don't have it). It should apply only to drivers that inline everything anyway (Mesa); on NVIDIA the calls are kept on purpose (see #27811). I've written that as an opt-in mode, `APS5_SPIRV_OPT=inline`, on my fork (Stan2032/AnyPS5-help-maybe#6). It inlines every helper and runs no other passes. Through the recompiler at 16 callees it gives 1.37M words in 16.6 s (most of that is SPIR-V validation of the one large function, which grows about 4x per doubling), and RADV's first copy_prop_vars goes from +1,305 MiB to +12 MiB. On a module the size of the 0x1ac4 program the validation could take minutes; nobody has tried it on a title yet.

AI-assisted: yes.
```

---

## 6. #13538 short follow-up — REPLACED by edit 7 (Stan prefers fixing his own recent comment in place). Kept as a fallback if an edit isn't possible.
https://github.com/boykopovar/AnyPS5/issues/13538

Why it's worth posting (Stan, 2026-12-01: follow-ups are fine when actually helpful): it corrects the follow-up's "I haven't written one", and it gives testers who build from source something they can use today. Recheck the thread and the numbers right before posting.

```markdown
I've since written the opt-in mode as Stan2032/AnyPS5-help-maybe#6 (`APS5_SPIRV_OPT=inline`, needs `ANYPS5_ENABLE_SPIRV_TOOLS`). Through the recompiler at 16 callees: 1,372,692 words in 16.6 s, mostly SPIR-V validation of the one large function, which grows about 4x per doubling. RADV's first copy_prop_vars goes from +1,305 MiB to +12 MiB, and lavapipe gives the same output and memory hashes.

AI-assisted: yes.
```

---

## 7. EDIT of Stan's follow-up 7312094575 — DONE by Stan (2026-12-01 14:25 UTC)
https://github.com/boykopovar/AnyPS5/issues/13538#issuecomment-7312094575

How: on that comment, "..." → Edit. Find the sentence in "Find", replace it with "Replace with", then Update comment. No @mention is added, so nobody is notified; the comment shows "edited", with its history.

Find:
```text
I haven't written one; this is the measurement.
```

Replace with:
```markdown
**Edit (Dec 1):** I've since written it as `APS5_SPIRV_OPT=inline` on my fork (Stan2032/AnyPS5-help-maybe#6). Through the recompiler at 16 callees it gives 1,372,692 words in 16.6 s, mostly SPIR-V validation of the one large function, which grows about 4x per doubling. RADV's first copy_prop_vars goes from +1,305 MiB to +12 MiB, and lavapipe gives the same output and memory hashes.
```

---

## 8. #13538: the same modules on NVIDIA (GTX 1050) — POSTED 2026-12-01 by Stan (comment 7317119543, corrected version without bare #5)
https://github.com/boykopovar/AnyPS5/issues/13538

Bare #5 replaced: upstream would link it to their own #5. Why it's needed: it's the first hardware-driver data for these modules, and it's on NVIDIA, where gccody (RTX 3080) and dantdmdarealguy (RTX 5080) report 8–11-minute compiles. Checked against data/gtx1050-results*.txt; thread rechecked at 16:20 UTC on 1 Dec: 30 comments, no replies to Stan; Mesa 16737 unchanged; #22944 head is now d6eaec1b9e (only reorders one call on the shader side, noted in the text); #28235, #22944 and #28469 not merged.

```markdown
The same synthetic modules on NVIDIA hardware: a GeForce GTX 1050, driver 582.67, Windows 11. Median of 4 runs of `vkCreateComputePipelines`, with peak process memory. Each module gets a random `OpSourceExtension` so the driver's shader cache can't serve it.

| callees (8 loads + 8 stores each) | `main` | one write lookup per 32-bit store (Stan2032/AnyPS5-help-maybe#5) | #22944 |
|---|---|---|---|
| 4 | 581 ms, 91 MiB | 216 ms, 71 MiB | 257 ms, 72 MiB |
| 8 | 1,584 ms, 132 MiB | 388 ms, 81 MiB | 507 ms, 86 MiB |
| 16 | 5,932 ms, 234 MiB | 895 ms, 103 MiB | 1,389 ms, 114 MiB |

(#22944 is measured at ac8141c. Its later pushes only move one `EmitBdaMarkWritten` call on the shader side, which I'd expect to leave compile time unchanged, but I haven't remeasured.) On this driver the gap grows with size. `main`'s time grows 2.7x and then 3.7x per doubling of callees, and the one-lookup change's 1.8x and then 2.3x, so it is 6.6x faster at 16 callees. #22944 and the one-lookup change together measure the same as the one-lookup change alone.

From the same runs:
- The fully inlined module (the one that avoids the `copy_prop_vars` blow-up on RADV, above) is 30x and 43x slower on NVIDIA at 4 and 8 callees. So the `APS5_SPIRV_OPT=inline` mode should stay Mesa-only.
- `DontUnroll` on `note_bda_write`'s probe loop changes nothing here.

This is compile time only, on synthetic modules. If someone who has the 0x1ac4 program on NVIDIA can try the one-lookup change merged onto main, that would show whether the trend holds at 2.9M words.

AI-assisted: yes.
```

## 9. #28515: ask for the failing shader request — POSTED 2026-12-02 by Stan (thread at 4 comments, updated 12:22 UTC)
https://github.com/boykopovar/AnyPS5/issues/28515

Why it's needed: the reporter tested PR 21776 (merged locally onto main) and PPSA01859 still aborts; oneandonlydean (collaborator) says 21776 "does not cover this case" and keeps the issue open. Nobody has the program, so nobody can see why the lane-table match doesn't take this loop. One run with `APS5_DUMP_SHADERS=failed` gives the file, and `agc_shader_replay` reproduces the error from it without the game. Checked: thread read 2 Dec (3 comments, all 1 Dec; no dump requested or attached); `failed` policy and the `shader_<address>_failed.req` name from ENVIRONMENT.md and ShaderDiagnostics.cpp on main fc294cbbb53. Re-read the thread just before posting: if someone already asked, don't post.

```markdown
Could you capture the request of the program that fails? One more run with `APS5_DUMP_SHADERS=failed` saves only the requests that fail, as `shader_<address>_failed.req` (here `shader_21703e4e00_failed.req`, or whatever address that run reports). With that file attached (zipped), the recompiler error replays offline with `agc_shader_replay`, without the game, so anyone can see which part of this loop #21776's per-lane table match rejects.

AI-assisted: yes.
```

## 10. PR 28469: the write side and RADV compile time — POSTED 2 Dec by Stan (issuecomment-7347430848) (~13:46 UTC; newest comment on the PR when checked)
https://github.com/boykopovar/AnyPS5/pull/28469

Why it's needed: 28469's body measures table-image reads on an RTX 5090. JJenkx wrote "Not measured: RADV pipeline compile time", and AMD is "Not measured". Writes are the shape of 12089 (Mafia: 1.36M pre-optimizer words from 28 table-image writes); only CodeRabbit linked it. Our data covers both gaps and checks the one risk we know from 13538: RADV inlining the new DontInline functions into a copy_prop_vars blow-up. It doesn't happen at this size.
Checked:
- Numbers from scratchpad tbench/radv.txt plus repeats (data/table-image-stores-2026-12-02.txt).
- Thread read 2 Dec: no write or RADV numbers.
- Commits: main fc294cbbb53; PR head cbde7360081 (merged cleanly onto that main); Mesa main 2f052e90.
- Re-read the thread just before posting.

```markdown
Numbers for the write side, since the description measures reads. Table-image `image_store` sites are what make the Mafia program in #12089 large (1.36M of its pre-optimizer words come from 28 table-image writes).

I took the `image_store` program from `verifyImageTableRegistration`, repeated the store N times, and recompiled it on `main` fc294cbbb53 and on `main` with this PR merged (cbde7360081), without SPIR-V Tools. I then built each pipeline with RADV (Mesa main 2f052e90, navi21) through Mesa's amdgpu drm-shim, so this is compile only, no GPU:

| table-image stores | `main`: words, RADV create, peak RSS | this PR |
|---|---|---|
| 8 | 938,641, 0.97 s, 99 MiB | 58,627, 0.45 s, 79 MiB |
| 16 | 1,876,157, 3.6 s, 180 MiB | 68,623, 1.2 s, 137 MiB |
| 28 | 3,282,437, 7.1-9.7 s, 303 MiB | 83,623, 2.3-3.2 s, 222 MiB |

The 28-store rows are three runs each; the others are one run. Time varies by up to a third between runs on this machine; memory doesn't.

On `main` each table-image store adds about 117k words; with the shared mode-switch function it adds about 1,250. RADV inlines the `DontInline` functions, and in #13538 that kind of inlining made Mesa's first `nir_opt_copy_prop_vars` quadratic. That doesn't show here: create time and peak memory both drop. This is synthetic; a replay of the saved #12089 request (`shader_1d80027000.req`) on this branch would show what it does for Mafia.

AI-assisted: yes.
```

## 11. #13538: which variables are left after the reorder; PR 5 on the real program — POSTED 2 Dec by Stan (issuecomment-7360743247) (22:28 UTC)
https://github.com/boykopovar/AnyPS5/issues/13538

Why it's needed: Tamalero (@Stan2032) wrote "I haven't found out yet which variables those are". We traced it, and we have a tool that answers it on the real program in one run. dantdmdarealguy (@Stan2032) tested PR 5 on the real modules, and acknowledging that it doesn't help this title is the honest close.
Checked:
- Thread at 22:25 UTC: 34 comments, the last 10:21 UTC (Stan's PDF). Mesa 16737: 4 notes, unchanged.
- Numbers from the LVSSA runs (bench README, 57bf2ef454a).
- Private emitters checked in SpirvBdaFault.cpp and SpirvFlowEmitter.cpp on main fc294cbbb53.
- PR 5 description updated with dantdm's result.

```markdown
@Tamalero thanks for running it on the real program. On which variables are left: with the reorder, every function's own locals are already SSA, so what reaches the post-inline `nir_lower_vars_to_ssa` (the one right after `nir_lower_global_vars_to_local`) is what inlining and that pass create. I traced it on the synthetic table-call modules (Mesa main 2f052e90, navi21 through the drm-shim, reorder on). At 16 callees it lowers 1,537 variables in the inlined main (47,312 blocks):
- 1,536 `return_tmp`, which `nir_inline_functions` creates, one per inlined call of a value-returning helper, with 1 to 4 stores each;
- one former `Private` global with 385 stores. AnyPS5 emits the BDA "faulted" flags and the loop guards as `Private`, so no pass before inlining can lower them.

On these modules the phi builder stays cheap: about 3 dominator-walk steps per lookup, growing linearly (7,660, 17,296 and 42,328 steps at 4, 8 and 16 callees). So the runaway you see needs something only the real program has. One candidate: `nir_phi_builder_value_get_block_def` walks up the dominator tree to the nearest definition and caches it in every block it passes. A value with a path that never stores it, or with a phi at an enclosing loop header whose preheader has no definition, walks to the top of the function, so at about a million blocks each such variable costs memory in proportion to the tree depth. [This patch](https://github.com/Stan2032/AnyPS5-help-maybe/blob/bench/compute-shader-cost/bench/compute-shader-cost/mesa/lvssa-trace-main.patch) (`LVSSA_TRACE=1`) prints every variable that pass lowers and the walk steps per call, so one run on 0x1ac4 would show whether it's the `return_tmp`s or the globals, and whether the walks are long.

@dantdmdarealguy thanks, that settles it for this title. The one-lookup change only touches stores, and 0x1ac4 has 6. I've added that to its description.

AI-assisted: yes.
```

## 12. #28515: please attach the .req file — POSTED 2 Dec by Stan (22:34 UTC)
https://github.com/boykopovar/AnyPS5/issues/28515

Why it's needed: keksimusmaximus captured `shader_217207ec00_failed.req` (9,788 code words, wave32) and pasted an excerpt plus the error chain, but attached no file, and the replay needs the file. Checked 22:31-22:40 UTC with the page reader: 5 comments, no attachment listed. Re-check that no file is attached before posting; if one is, don't post.

```markdown
Thanks! Could you attach `shader_217207ec00_failed.req` itself? GitHub takes it inside a `.zip`. `agc_shader_replay` needs the whole request (the code plus the captured descriptors and memory) to rerun the failing recompile without the game; the excerpt isn't enough to do that.

AI-assisted: yes.
```

## 13. PR 28476: RADV numbers for the per-build estimate — POSTED 3 Dec by Stan (issuecomment-7363520105) (00:43 UTC, the corrected version)
https://github.com/boykopovar/AnyPS5/pull/28476

Why it's needed: the description says "Intel's and RADV's compilers are not measured" and keeps the NVIDIA-calibrated estimate (128 MiB + 576 bytes per SPIR-V byte). Nobody in the thread has posted RADV numbers. Ours show RADV memory doesn't follow size in either direction, and the concrete risk is under-estimated builds admitted together on Linux.
Checked:
- Numbers re-measured on clean Mesa main 2f052e90 (tracing patches removed, library checked) on 3 Dec at 00:37 UTC, two runs each, identical to the first run within 1 MiB. Stan asked "are you 100% sure"; that review fixed five things: the build wasn't clean main, the copy_prop mechanism was overstated (it's about 1.3 GB of the 3.1 GB), Tamalero's 20 GB was with the reorder (main stopped at 14.9 GB), "would" became "could", 500x became "more than 500x", and RSS vs commit is stated.
- Tamalero's 0x1ac4 figures from 13538 (Stan's PDF).
- Thread read 3 Dec via the page reader: no RADV, Mesa or Linux-driver numbers.
- Re-read the thread just before posting.

```markdown
The description lists RADV as not measured, so here are RADV numbers, compile only: Mesa main 2f052e90 as navi21 through Mesa's amdgpu drm-shim, one build per process, against this PR's estimate of 128 MiB + 576 bytes per SPIR-V byte. "Growth" is peak RSS growth (Linux resident memory, not Windows commit); two runs of each module agreed to 0.1 MiB.

| module | SPIR-V words | RADV peak growth | estimate |
|---|---|---|---|
| synthetic table-call program, 4 callees | 23,023 | 200 MiB | 179 MiB |
| the same, 8 callees | 41,844 | 633 MiB | 220 MiB |
| the same, 16 callees | 70,839 | 3,096 MiB | 284 MiB |
| 28 table-image `image_store` sites | 3,282,437 | 256 MiB | 7,340 MiB |

So on RADV, as you found on AMD's own driver, memory doesn't follow size, here in both directions: from 11x under to 29x over. The table-call rows are the #13538 shape (deeply nested code with many inlined helper calls). On a 16-thread Linux host the limiter could start four of the 16-callee builds at once, as about 1.1 GiB of estimates, and at the single-build figure they would reach about 12 GiB between them. Tamalero's runs of Ratchet & Clank's real 0x1ac4 program (2,516,220 words) on RADV never finished: they were stopped at 14.9 GB on Mesa main and at 20.5 GB with a reordering patch, against an estimate of about 5.5 GiB.

On your open question of a per-driver constant: in your units, RADV needed 2.2, 3.9 and 11.2 KiB per SPIR-V byte for the 4-, 8- and 16-callee programs (it rises with size), and 0.02 KiB for the table-image one. That is a range of more than 500x, and its top is above AMD's 4.5 KiB. A constant large enough for the 16-callee row would put a 1 M-word module at about 43 GiB, so no constant fits RADV. For RADV at least, admitting on measured memory looks like the better of your two options.

AI-assisted: yes.
```


## 14. NEW ISSUE: six AGC tests fail on lavapipe from Mesa 26.1 on (compute shaders run with FTZ/DAZ) — POSTED 3 Dec 10:58 UTC by Stan as 28761
New issue at https://github.com/boykopovar/AnyPS5/issues/new

Why it's needed: contributors on lavapipe from Mesa 26.1 or later (current Arch, Fedora) see six AGC tests fail on main, and CI will too once its Linux runner's Mesa passes 26.1. The cause is a Mesa change nobody upstream has named.
Checked:
- Six tests fail on lavapipe built from mesa-26.2.6 (8e87a503e) and from main 2f052e90, and pass on Ubuntu's 25.2.8. AnyPS5 main b396d834cb0, LLVM 20.1.2.
- Causation: with the lp_cs_tpool.c condition disabled, all six pass.
- Mesa commit 76cdbcb9 found through the GitLab API.
- CI workflow read: Windows lavapipe only on non-PR runs, for video_out only; Linux uses the runner's Mesa.
- No open issue or PR names this. The open f64 PRs touch other test files.
- Re-search for duplicates before posting.

```markdown
**Title:** AGC: six tests fail on lavapipe from Mesa 26.1 on, which runs compute shaders with FTZ and DAZ (Mesa 76cdbcb9)

### What happens

On lavapipe built from Mesa 26.2.6 or from Mesa main (2f052e90), these tests fail on AnyPS5 `main` b396d834cb0. With Ubuntu 24.04's lavapipe (Mesa 25.2.8) they pass:

- `agc_driver_f64_arithmetic_nan`: `v_mul_f64 -v[4:5] |v[6:7]| of 0x7ff0000000000000 and 0x0000000000000001 is 0xfff8000000000000, expected 0xfff0000000000000`
- `agc_driver_f64_div_scale_denormal_modes`: `v_div_scale_f64 without a known float mode of div_scale(value, value, num) with 0x0000000000000001 and 0x3ff0000000000000 is 0x0400000000000000, expected 0x04d0000000000000`
- `agc_driver_f64_fma_denormal_modes`
- `agc_driver_f64_trig_preop_denormal_modes`
- `agc_driver_f16_f64_output_modifier_zero`: `v_add_f64 mul:2 FLOAT_MODE 0x000000f0: lane 3 word 0 is 0x00000000, expected 0x00000001`
- `agc_driver_d16_depth_copy`: `the D16 to D24 encoding of code 129 does not match the quantized float`

### Cause

Mesa commit [76cdbcb9](https://gitlab.freedesktop.org/mesa/mesa/-/commit/76cdbcb9) ("llvmpipe: disable denorms in compute shaders on x86/sse", April 2026). `lp_cs_tpool.c` now sets MXCSR FTZ (and DAZ, where the CPU has it) for every compute job that isn't an OpenCL kernel. So Vulkan compute shaders read denormal inputs as zero and flush denormal results, f64 included. lavapipe reports neither `shaderDenormPreserveFloat64` nor `shaderDenormFlushToZeroFloat64` (25.2.8 and 26.2.6 alike), so the spec allows this.

With that one condition disabled in a local lavapipe build, all six pass again.

### Where it shows up

- CI isn't failing yet. The Linux job uses the runner's own lavapipe, and Ubuntu 24.04's 25.2.8 passes. The Windows job unpacks lavapipe 26.2.6 only for non-PR runs, and registers it for the video output tests only. Linux CI will hit this when its runner's Mesa reaches 26.1.
- Anyone testing on lavapipe from Mesa 26.1 or later sees these six fail on `main`. A tester in #22446 already runs llvmpipe from Mesa 26.2.7.

### Possible direction

The f64 add/mul, div_scale, fma and ldexp tests already skip some results with "the device flushes f64 denormals without DenormPreserve support". On these builds some div_scale and fma rows still fail despite that, and the other four tests have no such skip. A skip that also covers devices reading denormal inputs as zero, or a startup probe of whether compute shaders flush, could handle these. I haven't written one. The open f64 PRs I checked (#22034, #22446, #26101, #27859, #28479, #11483) touch other test files.

**Environment:** Linux, Intel Xeon (AVX2, DAZ), LLVM 20.1.2, lavapipe built from `mesa-26.2.6` (8e87a503e) and from main 2f052e90, release builds. Tests run through ctest with `ANYPS5_REQUIRE_VULKAN=1` and `ANYPS5_NO_SHADER_CACHE=1`.

Separately, `agc_driver_texture_sparse_levels` is skipped on 25.2.8 but fails on both newer builds. I haven't looked into it, and it isn't caused by the change above.

AI-assisted: yes.
```

## 15. #28761 follow-up: d16_depth_copy is a lavapipe miscompile, not allowed flushing — POSTED 3 Dec by Stan. Reply from oneandonlydean (collaborator): send the small roundedShift PR, with a short comment at that line so nobody simplifies it back; the five f64 tests stay tracked in the issue (web-fetch, re-read 3 Dec 12:03 UTC; exact phrase: "A short comment at that line saying it works around the llvmpipe fold would help")
Comment on https://github.com/boykopovar/AnyPS5/issues/28761

Why it's needed: the issue says the spec allows all six failures. That's wrong for `agc_driver_d16_depth_copy`: lavapipe miscompiles AnyPS5's integer code there, and a one-line change avoids it. Evidence: data/lavapipe-daz-miscompile/.
Checked:
- Standalone shader: 25.2.8 gives 0x8101, 26.2.6 gives 0x8100, and 26.2.6 with the attribute gives 0x8101. low = 0x807eff7f (computed).
- IR/asm: the value is stored with llvm.x86.avx.blendv.ps.256 and compared with vcmpneqps (fcmp une). opt-20 does the fold under IEEE and keeps is.fpclass under preserve-sign or dynamic.
- The AnyPS5 test with the shader cache off: it fails on 26.2.6 and passes with the attribute. The five f64 tests still fail with the attribute.
- Workaround on upstream main 64386d72c5d: d16 passes on 25.2.8, 26.2.6 and main (2f052e90 plus the unrelated !45313 and !45970). With the line reverted it fails on 26.2.6.
- Mesa main 3305d8e9d (3 Dec) is unchanged. The GitLab API search found no matching Mesa issue or MR.
- Live thread re-read 3 Dec 11:34 UTC: no comments, no labels, no linked PRs.

```markdown
Correction for `agc_driver_d16_depth_copy`: this one isn't the allowed flushing described above. From 26.1 on, lavapipe miscompiles the integer rounding in `DepthConvert.comp`.

- In `roundedShift`, gallivm stores the 32-bit `low` word inside a divergent branch with a float blend (`llvm.x86.avx.blendv.ps.256`), so it reaches LLVM as a bitcast from float. llvmpipe sets no `denormal-fp-math` attribute, so LLVM assumes IEEE denormals and folds `(low & 0x7fffffffu) != 0u` into a float compare with zero. Since 76cdbcb9 the compute threads run with DAZ, so a `low` whose bits look like a denormal compares equal to zero. For code 129, `low` is 0x807eff7f: the sticky bit is lost and the D24 value comes out 0x8100 instead of 0x8101.
- A standalone compute shader with `roundedShift` and `d16ToD24` copied from `DepthConvert.comp` gives 0x8100 for code 129 on lavapipe 26.2.6 and 0x8101 on 25.2.8.
- I added `"denormal-fp-math"="preserve-sign,preserve-sign"` to the compute functions in llvmpipe's `lp_state_cs.c`, with DAZ still on. The standalone shader then gives 0x8101 and `agc_driver_d16_depth_copy` passes. The five f64 tests still fail with that change, so the explanation above holds for them.
- Mesa main (3305d8e9d, 3 Dec) is unchanged, and I found no Mesa issue or MR about it.
- On AnyPS5's side, `sticky = (low << 1u) != 0u;` avoids the fold. On main 64386d72c5d the test then passes on lavapipe 25.2.8, 26.2.6 and Mesa main, and fails on 26.2.6 without it. Rewriting the test as `low != 0u && low != 0x80000000u` doesn't help: LLVM folds that to the same compare. It's a workaround for a Mesa bug, but I can send it as a small PR if you'd rather not wait for Mesa.

AI-assisted: yes.
```

## 16. AnyPS5 PR: the roundedShift fix the maintainer asked for on 28761 — reply POSTED 3 Dec by Stan (comment 7384642338); branch pushed, fork draft PR 7. oneandonlydean (7384996297): "please open it yourself once #28235 is merged"; 28235 "has passed review and is waiting on its Windows check". NEXT: open the upstream PR when 28235 merges (body on the page).
Open-PR limit: Stan has 1 open (28235) and none merged, so a second PR would be auto-closed. Plan: push the branch, post a short reply on 28761 (on the page), open the PR when 28235 merges.
Branch fix/agc-depth-convert-sticky-bit (local, on main d36a492374d): shader one-liner + debt fragment docs/dev/debt/changes/agc-depth-convert-sticky-bit.md. Stan writes the code comment (CONVENTIONS: debt comments only by a human). PR body is on the page (ticket p28761).
Checked: d16 main fails on 26.2.6 and Mesa main, change passes on 25.2.8/26.2.6/Mesa main; validation 1.4.363.1 clean; check_conventions and debt_fold --check pass; a comment line passes the checker only with the fragment (tested with temporary commits); no open PR (all 2,274 heads) changes DepthConvert.comp. Thread re-read 12:03 UTC: 2 comments, no linked PRs.


## 17. PR 21776 heads-up — POSTED 3 Dec by Stan, but in Discussion 21176 (Watch Dogs bring-up; discussioncomment-20115590), mentioning @relativespace2K. Was READY TO POST: branch pushed (fork draft PR 8, 907e602). Text on the page (ticket c21776), updated with execution results (waterfall test runs at 8/16 lanes; control fails). Sweep done: ^agc_ on 25.2.8 with main+21776+patch has only the known failures; shader_* 16/16.
Comment on https://github.com/boykopovar/AnyPS5/pull/21776 (author relativespace2K). Evidence: data/28515-waterfall-lane-tables/.

## 18. 28515 reply — POSTED 3 Dec by Stan (issuecomment-7387160360; links the discussion comment and the branch). Was READY after 17 (page ticket c28515c; Stan inserts the link to his 21776 comment). Thread re-read ~16:50 UTC 3 Dec.
Comment on https://github.com/boykopovar/AnyPS5/issues/28515. Short: what fails, where, the branch to test on PPSA01859.

## 19. Discussion 21176 Watch Dogs follow-up — POSTED 3 Dec by Stan (top-level, discussioncomment-20115874)
## 20. PR 21776 pointer — POSTED 3 Dec by Stan (issuecomment-7387599712)


## Replies received 3 Dec (others)
- #28515 eudaryon (issuecomment-7393089970): merged topic/shader-lane-table-observed-loads into main 192c4e4, no conflicts; PPSA01859 gets past the error and presents in-game frames.
- #28515 oneandonlydean (issuecomment-7393674050): asks for a PR with the two commits on top of #21776, may say it depends on #21776.
- #13538 Tamalero (issuecomment-7370253450): with the reorder the real 0x1ac4 program passes both earlier blow-ups; RADV's general opt loop still needs >26 GB at 138 s (29,507 return_tmp variables).
- #28476 oneandonlydean (issuecomment-7366580371): estimate holds only for NVIDIA; RADV 11x over.

## 21. 28515 reply to eudaryon/oneandonlydean — POSTED 3 Dec by Stan (issuecomment-7395120331)
## 22. PR for the two commits on top of 21776 — OPENED 4 Dec by Stan as #28866 (head 907e602e9c5, body identical to page text; 28235 closed first for the limit). Was: AFTER 28235 MERGES (page ticket p28515; body in data/28515-waterfall-lane-tables/pr-body.md; main's check_conventions --title --body passes; Unblocks PPSA01859 #9093)

## 23. 28235 CI approval ask — WITHDRAWN 4 Dec before posting (premise wrong, see LOG). Basis: Build/Emscripten "Action required"; pr_ready.py FAILED includes action_required; 2 approvals; merges clean with main 5ff6ec4; 28229/28242 same day are queued. Not confirmed with pr_ready --explain.
## 24. 7345 RE4 capture ask to the reporter — POSTED 4 Dec by Stan (issuecomment-7408188078). Reporter offered the blob in the opening post; nobody asked; nobody tested 21776 on RE4. Text changed to APS5_DUMP_SHADERS=2070b5a700, which works on v0.1.6 and main (=failed dumps everything on v0.1.6).
## Considered and not drafted (4 Dec): 7459 Ghostrunner — frankea's chain is a pointer-keyed column (#8939 covers it on main per their replay), not our lane-table shape; asking them to test our branch would be low value. 21776 — re-run requested tests once it is actually rebased.

## Replies received 4 Dec
- #28515 oneandonlydean (issuecomment-7395674476): open the in-game PR first, then roundedShift ("one after the other"). No reply needed.
## 25. Discussion 21176 WDL follow-up — POSTED 4 Dec by Stan (discussioncomment-20134793). Was READY (page ticket c21176wdl; text data/28515-waterfall-lane-tables/wdl-followup-21176.txt)
## 26. 13538: NIR vs ACO memory + nir-pass-rss patch — POSTED 4 Dec by Stan (issuecomment-7416017778). Was READY (page ticket c13538f; data/radv-optloop-2026-12-04.txt)
## 27. #28861 lavapipe 25.2.8 crash report to JJenkx — POSTED 4 Dec by Stan (issuecomment-7424307733). Was READY 4 Dec ~18:45 UTC (page ticket c28861; text and evidence data/pr28861-lavapipe-2026-12-04.txt). Basis: full rebuilds on main 63b98e5 and 2c43b61 + PR head 50f742d; flat_apertures_2..5 SEGFAULT on Mesa 25.2.8 (3/3, 2/2), 14/14 pass with only the DontUnroll line reverted, crash returns when restored; 26.2.6 passes. PR's run skipped the Linux job. Thread re-read: 2 comments, 2 approvals (MarcZX10, Plyxen), no Linux test.
## 28. #21776 CodeRabbit heap-span finding, checked, with fix — POSTED 4 Dec by Stan (issuecomment-7424313447). Was READY (page ticket c21776span; text data/21776-span-bound/comment.md). Fork branch topic/lane-table-span-bound ef185a790d5 on 21776 a18f8b8 (base branch base/pr21776-a18f8b8), draft fork PR 10, subscribed. Basis: LaneRecords sets size = heap GetSize; subscribeIndex/finishImageTables use header size; lane shader branch unused size. New verifyLaneImageTable check fails without fix (2,240,000 vs 2,097,152), passes with; 204/204 ^agc_shader_|table|waterfall|disk_cache; waterfall 8/16 lanes pass, 0 VUID. Not raised on 21776 thread (re-read).
## 29. #28967 flat_aperture_lds_bounds skip hides a real bug (#28316 fixes it) — POSTED 4 Dec by Stan (issuecomment-7424893587). Was READY 4 Dec ~21:30 UTC (ticket c28967; data/ci-2608/c28967.md)
## 30. #28861 follow-up: crash also on Mesa 26.0.8 (CI's) — POSTED 4 Dec by Stan (issuecomment-7424884361). Was READY (ticket c28861b; data/ci-2608/c28861b.md)
## 31. #28761 reply to Plyxen: the 13 are not this issue's cause — POSTED 4 Dec by Stan (issuecomment-7424876182). Was READY (ticket c28761p; data/ci-2608/c28761.md)
## 32. #28861 Mesa bisect result to JJenkx (fix 63b89856, in 26.2.6, not 26.0.8/26.1.8) — POSTED 4 Dec by Stan (issuecomment-7426436620). Was READY 4 Dec ~23:00 UTC (ticket c28861c; data/ci-2608/c28861c.md)
## 33. #28316: after #28967 the test is skipped on lavapipe; drop the 4 lines — POSTED 5 Dec by Stan (issuecomment-7437349890). Was READY 5 Dec ~08:30 UTC (ticket c28316; data/ci-2608/c28316.md)
## 34. #28866 CI approval request to oneandonlydean — POSTED 5 Dec by Stan (issuecomment-7445470115). Was READY 5 Dec ~21:30 UTC (ticket c28866ci; data/ci-2608/c28866ci.md). Basis: run 47316015442 awaiting approval; CONTRIBUTING queue rule; queue has 17 unblocks PRs.
## 35. #28866 reply to matiasblancor: discriminating red arm — POSTED 5 Dec by Stan (issuecomment-7447989310). Was READY 5 Dec ~23:00 UTC (ticket c28866red; data/ci-2608/c28866red.md)
## 36. #29202 lavapipe results + check_skips catch + div_scale data — POSTED 6 Dec by Stan (issuecomment-7454113325). Was READY 6 Dec ~00:45 UTC (ticket c29202; data/ci-2608/c29202.md)
## 37. #28866 update note (21776 9c88547, re-checked, CI waits, Conventions repo-wide) — POSTED 6 Dec by Stan (issuecomment-7455028655). Was READY 6 Dec ~09:00 UTC (ticket c28866upd; data/ci-2608/c28866upd.md)
## 38. #28866 CodeRabbit 6 Dec review: 4 Majors are #21776 code (blame) — POSTED 6 Dec by Stan (issuecomment-7456334281; earlier text ending "report back"). Was READY 6 Dec ~10:00 UTC (ticket c28866cr; data/ci-2608/c28866cr.md)
## 39. #28866 partial-quad answer + gather debt — POSTED 6 Dec by Stan (issuecomment-7457724744). Was READY 6 Dec ~11:30 UTC (ticket c28866pq; data/ci-2608/c28866pq.md)
## 40. #28469 reply to milescoviello: the 1/4-7 compares in a logged module are table-image swizzles — POSTED 6 Dec by Stan (issuecomment-7464498699). Was READY 6 Dec ~19:45 UTC, optional (page ticket c28469sw; text data/28469-swizzle/comment.md; evidence data/28469-swizzle/findings.txt)
## 41. #28761 d16 note after #29202 closed the issue — POSTED 6 Dec by Stan (issuecomment-7466548653). Was READY 6 Dec ~23:00 UTC (page ticket c28761d16; text data/ci-2608/c28761d16.md)
## (refresh) roundedShift PR text (Waiting ticket p28761) rewritten 6 Dec for #28761 closed via #29202, 4 Mesas incl. 26.0.8, main 0090424f18b, #28875 overlap note; data/ci-2608/p28761-pr-body.md
## 42. New issue: bindless segfault — POSTED 7 Dec by Stan. Was READY 7 Dec ~00:30 UTC (page ticket ibindless; text data/ci-2608/i-bindless-segv.md)
## 43. #21776 merge-with-main offer — WITHDRAWN 7 Dec (relativespace2K rebased himself to 2ca5bb9, same resolution). Was READY 7 Dec ~01:00 UTC, optional, after #42 (page ticket c21776merge; text data/ci-2608/c21776merge.md)
## 44. #28866 update note — POSTED 7 Dec by Stan. Was READY 7 Dec ~10:30 UTC, after #42 (page ticket c28866upd2; text data/ci-2608/c28866upd2.md)
## 45. #21776 lane tables vs bindless heap — POSTED 10 Dec by Stan. Was READY 10 Dec (page ticket c21776bindless; text data/ci-2608/c21776bindless.md)
## 46. #21776 bindless fix follow-up — POSTED 10 Dec by Stan (issuecomment-7597535964). Was READY 10 Dec (page ticket c21776bindlessfix; text data/ci-2608/c21776bindlessfix.md)
## 47. Issue #30095 flat_apertures since #28861 — POSTED 10 Dec by Stan (no real duplicate found; GitHub's similar-issues hint only). Was READY 10 Dec (page ticket iflatap; text data/ci-2608/i-flatapertures.md)
## 48. #21776 lavapipe re-run of 0d71c78 — POSTED 11 Dec by Stan. Was READY 11 Dec (page ticket c21776rerun; text data/ci-2608/c21776bindlessrerun.md)
## 49. #28866 update note (fb4b562) — POSTED 11 Dec by Stan. Was READY 11 Dec, after #48 (page ticket c28866upd3; text data/ci-2608/c28866upd3.md)
## 50. #30095 follow-up: #30107's skip no longer needed (a121297) — POSTED 11 Dec by Stan (issuecomment-7626108210). Was READY 11 Dec ~12:40 UTC, optional (page ticket c30095skip; text data/ci-2608/c30095skip.md)
## 51. #28866 update note (8f666b2 = merge of 21776 c0afc14) — POSTED 11 Dec by Stan. Was READY 11 Dec ~16:25 UTC (page ticket c28866upd4; text data/ci-2608/c28866upd4.md)
## 52. #29543 reply to oneandonlydean's 'any update?' (7694083015): Mesa MR 45970 still open; nothing left on AnyPS5 side — POSTED 15 Dec by Stan (issuecomment-7710697353). Was READY 14 Dec ~12:20 UTC (page ticket c29543upd; text data/ci-2608/c29543upd.md)
## 53. #28866 reply to cmsierrave-coder's changes-requested review (rebase done 14 Dec) — MERGED into ticket 55 (17 Dec). Was READY 17 Dec ~09:30 UTC, optional (page ticket c28866rebase; text data/ci-2608/c28866rebase.md)
## 54. #7345 RE4 branch-test ask (wave64 fix, fork PR 11) — POSTED 17 Dec by Stan (issuecomment-7818346998). Was READY 17 Dec (page ticket c7345branch; text data/re4/c7345branch.md)
## 55. #28866 note: rebase done + wave64 commit 8dcce07 (RE4 fix) — POSTED 17 Dec by Stan (issuecomment-7818333891). Was READY 17 Dec (page ticket c28866wave64; text data/re4/c28866wave64.md); post before 54
## 56. #21776 question: LaneModes per mode instead of per record (evidence: pixel-exact implicit LOD incl. mixed sizes) — POSTED 17 Dec by Stan (issuecomment-7818369312). Was READY 17 Dec, after 55 and 54 (page ticket c21776lanemodes; text data/re4/c21776lanemodes.md)
## 57. #28866 note: one-mode commit 2bca4de (relativespace2K's follow-up) + thanks to B-Howell — POSTED 18 Dec by Stan (issuecomment-7839474357). Was READY 18 Dec (page ticket c28866onemode; text data/re4/c28866onemode.md)
## 58. #29281 lavapipe test of the merged path + branch-range repro (test commit f5225c9 on fork branch test/two-site-table-call-dispatch) — POSTED 18 Dec by Stan (issuecomment-7846558932). Was READY 18 Dec (page ticket c29281test; text data/29281/c29281test.md). Optional.
## 59. #29281 refuse-instead-of-throw fix b93c174 (fork branch test/two-site-table-call-dispatch) — POSTED 18 Dec by Stan (issuecomment-7847994746). Was READY 18 Dec (page ticket c29281refuse; text data/29281/c29281refuse.md). Optional.
## 60. #29281 SCC refusal fix a814598 (fork branch test/two-site-table-call-dispatch) — POSTED 19 Dec by Stan (issuecomment-7858875957). Was READY 18 Dec (page ticket c29281scc; text data/29281/c29281scc.md). Optional.
## 61. #29281 call-site check before table read, 3ffc8b6 (fork branch test/two-site-table-call-dispatch) — POSTED 19 Dec by Stan (issuecomment-7864434753). Was READY 19 Dec (page ticket c29281sites; text data/29281/c29281sites.md). Optional.
## 62. #28866 conflict cleared (merged 21776 747bc94 -> 2a203ee) + thanks to B-Howell — POSTED 19 Dec by Stan (issuecomment-7865813979). Was READY 19 Dec (page ticket c28866rebase19; text data/re4/c28866rebase19.md).
## 63. #28866 reply to oneandonlydean blocker (FormatVersion 126 collision, review ~7895315704 per page summary) — fixed in 8865b87 (merged 21776 c6ad05f, FV 129 vs main 126; debt doc line) — POSTED 21 Dec by Stan (issuecomment-7911490030). Was READY 21 Dec (page ticket c28866fv; text data/re4/c28866fv.md).
## 64. #29281 callee-entry SCC fix 237fa22 (fork branch test/table-call-merge-callee-scc, on Remi-Bon head c3aace9) — POSTED 21 Dec by Stan (issuecomment-7913427362). Was READY 21 Dec (page ticket c29281callee; text data/29281/c29281callee.md).
## 65. POSTED 23 Dec by Stan as issue #32136. Was NEW ISSUE: agc_driver_f64_div_scale_third_value fails on lavapipe Mesa 26.1+ (±DBL_MIN rows flushed; test from #30890) — READY 21 Dec (page ticket idivscale; text data/divscale/issue.md).
## 66. WITHDRAWN 22 Dec (Vemast fixed it himself in bb46ac8 / head 08441eb; our probes give maxKey 63 for UMax and Or there). Was: #31669 comment: sentinel escapes via UMax32/BitwiseOr32; fix f5cd96b on fork branch prep/31669-sentinel-ops — READY 21 Dec (page ticket c31669; text data/31669/c31669.md).
## 67. #21776 reply to THEMANnt review 6452452054: NonUniform chain check, test-only commit 3b0a175 (fork branch prep/21776-nonuniform-chain, on affefa7) — POSTED 23 Dec by Stan (issuecomment-7987192524, per page summary). Was READY 23 Dec (page ticket c21776nonuniform; text data/21776/cnonuniform.md).
## 68. #32147 (maxcurzi, fixes #32136): 4-lavapipe confirmation of 70b3060 with VVL + both mutations; owns the too-wide rule and the "passes" vs skip-code wording — POSTED 23 Dec by Stan (issuecomment-7988314042). Was READY 23 Dec (page ticket c32147; text data/32147/c32147.md).
## 69. Edit of 21776 comment 7987192524: "52 tests pass" -> 47 pass, 5 skip on lavapipe — DONE 23 Dec by Stan (edit confirmed). Was READY 23 Dec (page ticket c21776edit; text data/21776/cnonuniform-edited.md).
## 70. #31953 (DannyOppenheimer, nested key budget): lavapipe run on 25.2.8/26.0.8 with control, and the CopyRecords merge trap with #21776/#28866 — POSTED 23 Dec by Stan (issuecomment-7990221495). Was READY 23 Dec (page ticket c31953; text data/31953/c31953.md).
## 71. #29281 correction (Remi-Bon): our 9ca3f42/c3aace9 cost a liveness pass per dispatch; fix b274971 — DROPPED 24 Dec, never posted: the PR merged with ee76fc3, which checks once per cached site. Was HELD 23 Dec for a second look on 24 Dec or later, NOT on the page (text data/29281/c29281once.md). Gate: need = Remi-Bon is being asked to take 237fa22 now; type = correcting our own code; before handing over re-read the thread, re-check head/main, re-run the timing.
## 72. PR #33737: draws can reuse an old copy of game memory — OPENED 27 Dec 23:55 UTC by Stan, text checked against data/pr4/pr_body.md (topic/agc-draw-snapshot-epoch-zero 716486ad2ca).
## 73. PR #33738: three tests that can fail on a busy machine — OPENED 27 Dec 23:55 UTC by Stan, text checked against data/race/pr_body.md (fix/agc-tests-idle-store-race 0766d635071).
## 74. PR #33739: stop skipping four tests that work again — OPENED 27 Dec 23:55 UTC by Stan, text checked against data/flat/pr_body.md (fix/agc-flat-lds-bounds-run-on-lavapipe 8f3899aa029).
## 75. PR #33740: three tests that fail at random on main — OPENED 27 Dec 23:55 UTC by Stan, text checked against data/dma/pr_body.md (fix/agc-tests-dma-queue-empty 33fdf8721dc).

- 28 Dec, #28866 reply to IvanFogel (issuecomment-8152193710), text data/ivan/reply.md. POSTED by Stan.
- 28 Dec, PR #33977 (slowdown fix), text data/hdrpr/pr_body.md. POSTED by Stan.

- 28 Dec, #33465 evidence comment (issuecomment-8154202904), text data/c33465/comment.md. POSTED by Stan.

- 31 Dec, PR #35010 (table store DST_SEL), text data/tablesel/pr_body.md. POSTED by Stan.

- 31 Dec, #33977 reply to videogamer10293 (header test f879e02), text data/hdrtest/comment.md. POSTED by Stan 18:30 UTC (issuecomment-8262310303; key lines match the draft, table rendering not checked).

- 2027-01-01 01:02 UTC: new PR "test(agc): run the bindless heap tests on lavapipe again", text data/blskip/pr_body.md. OPENED by Stan 1 Jan 11:12 UTC as PR 35094, head 0b918c88752, live text identical to the prepared text.

- 1 Jan, #35010 description edited by Stan (bindless-lookup line removed). Verified live 11:30 UTC.

- 1 Jan, PR #35184 opened by Stan (15:41 UTC), text data/waterfall-in-place/pr_body.md. Verified: text and head match.
- 1 Jan, PR #35212 (PR 5) opened by Stan, text data/pr5/pr_body.md. Verified.

- 2 Jan, #35376 (draft PR, Rounding), text data/tablernd/pr_body.md. POSTED by Stan.
- 2 Jan, #35408 (PR, Skipped), text data/skipped-load/pr_body.md. POSTED by Stan.
- 2 Jan, #35407 (draft PR, Choice), text data/lane-choice/pr_body.md. POSTED by Stan.
- 2 Jan, #35549 (PR, Pointers), text data/pointers/pr_body.md. POSTED by Stan.
- 2 Jan, #35550 (PR, Branches), text data/rawoffset/pr_body.md. POSTED by Stan.
- 2 Jan, #35407: description replaced by Stan with data/lane-choice/pr_body.md.
