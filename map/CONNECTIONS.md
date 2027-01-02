# Connections

What links pieces of this project that look unrelated. Stan's idea, 1 Jan 2027. A link goes in only with the fact behind it; a guess goes under "Checked, no link" or "Open" until a run or the code settles it. Loose links would make everything look connected.

Tool: `python3 map/impact.py REPO OLDMAIN..NEWMAIN BASE..HEAD` ranks new main commits by the rare names and files they share with our diff.

**How good it is (measured 1 Jan, two past cases only):** #21199, which broke #21776's matcher, ranks 4 of 269; #19096, which changed what PR 12 relies on, ranks 5 of 307. Reading every commit that shares a file means 31 and 33. It can't see links that exist only when the code runs: it put #28291 first for the bindless tests, but on common words, not for the real reason. So: rerun the tests after any change to the driver or the recompiler, whatever the ranking says.

## Mechanisms that reach across topics
| Mechanism | Shows up in | Consequence |
|---|---|---|
| A value's operands are found by position and count | #21199 added one operand to buffer loads; #21776's matcher then rejected every load, silently (fixed in d19fca52a33) | a change to any IR opcode's operands: search for `ArgumentCount() !=` on that opcode |
| Lavapipe runs a uniform load when no lane is active | #29543, the bindless test skips, the SPIRV-Tools bindless test skip, Mesa MR 45970 | one Mesa release settles all of them |
| Lavapipe flushes or keeps denormals by version | #28761, #29202, #32136 (div_scale), the d16 copy fix (#32972) | a numeric failure on one Mesa only: check this first |
| Two PRs add to one test list line | #28866 against the bindless PR, #35010, PR 12 and the rounding fix | each pair conflicts in agc_driver_image_table_tests.cmake; keep both sides |
| Two branches raise one version number to the same value | #28866 and main, 20 Dec (blocked): a clean merge, wrong result | compare version constants before any merge |
| A skip hides whether a change works | the bindless tests, skipped on lavapipe since December; while skipped, 15 of 19 heap tests said nothing about any change to the heap | when a skip goes, rerun every open PR that changes the code behind it, and first check the PR can reach that code at all |

| A texture chosen per lane is planned as one image per choice | #3401 (branch form, Ghost of Yotei), #34602 (two EXECs), our branch-free form, #28866 (each lane's own table entry) | a change to WebSelector or LaneSelector: rerun pickf.py and pick2.py, above all the shapes whose halves come from two lanes |

| A lane mask is built by LLVM with XOR and OR at joins, and carried round loops | #28866 (AND only, wave32 only), PR 9 (Watch Dogs, two special rules), the general proof in GAPS J | one proof covers all three; a change to how EXEC is represented (#21199 style) hits them all |
| When no proof holds, the tracker guesses one descriptor source and checks it at run time (#22767); a wrong guess is a loud stop, `BDA access failed: address=0x0 ... reason=8` | The Last of Us Part I (298 times in one run, #34569), the "new T# every pass" loop (GAPS J), any issue that quotes reason=8 | a "compiles" result says nothing until the plan is known and the shader has run |
| A barrier or exchange inside an `if` that a whole host group skips | 8-lane LDS loss, upstream's fix-shader-flat-lds-wave-barrier.md, the "wrong" memory fuzz results of 1 Jan | 8-lane hosts only; compare with a 32-lane run before calling anything a bug |

| Two memory loads with the same operands count as the same value (`EquivalentValue`, mode ByOperands); only s_load, s_buffer_load and global/flat loads are compared this loosely, buffer_load is not | the wrong sampler in #35407 (CodeRabbit, 2 Jan); main's own lane and branch comparisons | any new comparison of two values that decide *which* descriptor: use `SameInstruction`, and test with a global load overwritten in between (reload.py) |
| A descriptor read copied for planning has no value on the GPU (`planningOnly`) | Registers (undefined SPIR-V ID), Computed (its run-time check) | never let a run-time check use a planning copy; use the word the shader loaded |
| The sampled value is right but the next one is missing | Pointers: the check follows pointers of skipped branches; seen as "stopped" in every web test | rerun with Pointers merged before calling a stop a limit |

## Our work against itself (merge test, main b8ea0822214)
#28866 conflicts with the bindless PR, #35010, PR 12 and the rounding fix, each time only in that test list. All other pairs merge cleanly.

## Waiting on each other
#21776 (merged 1 Jan) -> #28866 -> PR 9. #35010 -> PR 12 and the rounding fix. Mesa MR 45970 -> the last #29543 skip. #34602 -> the per-lane texture choice. A title capture -> #33977, and #35212 (PR 5)'s case; #34931 is the tool for it.

## Checked, no link
- #35010 and #28866 both touch ImageTableAbi.hpp: #28866 only rewords a message, so the version numbers do not clash (1 Jan).
- #35010 (table stores) and the bindless heap: I listed this as a link on 1 Jan because both write table records. Wrong: only sampled images can use the heap. The fault-injection run showed it before the code did, since the heap runs passed with the heap broken. The same rule (`BindlessCandidate`) keeps #28866's lane tables, nested tables and PR 12's stores off the heap.
- #34618 (TYPE 3 buffer loads keep their destination) and #28866: same area as #21199, but it adds no operand to a load, so the lane matcher is untouched. Its one conflict, in ShaderDiskCache.hpp, is with main itself (read at 10391909aab, 1 Jan).
- #35010 / rounding fix vs the bindless lookup: cannot meet (BindlessCandidate takes Sampled images only). Texts that said otherwise were corrected 1 Jan.
- #35035 vs the rounding fix: render-target export vs image store, no shared path, merge cleanly.
- #35024 (bt-rs, measured on a PS5): a D16 image read of 1 or 3 components keeps the upper half of the last VGPR; main clears it (`image_msaa_load` already keeps it). Code fix offered by Nawid3333 and invited by oneandonlydean: **not ours**. Nawid3333: none of 1,725 logged D16 reads in 24 titles is odd.
- Idea, unverified: the format bits #35010 puts in the table flags word could also tell D16 *reads* through a table to round 32-bit floats toward zero (documented debt: they round to nearest, so a value above 65519 becomes Inf instead of 65504). Only after #35010 merges; check first that a title does this.
