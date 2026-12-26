DECIDED 26 Dec: do not post (nobody asked; PR blocked and its head will change). Re-measure only on a head that is ready to merge.
HELD. Not before 26 Dec, after a fresh read of the thread and head (tested head: e0f1c2036ab, main cf49d759856).
25 Dec 15:15: flat_apertures part REMOVED: oneandonlydean's 24 Dec comment (seen as a summary) already gives the failing check, the cause in DefineBdaByteWriteFunctions / SpirvStoreReach and two fix options.
What is left: compile cost, which nobody on the thread mentions. Author measured run time only (RTX 5060, up to 66x faster).
Need test: does it change a decision? Yes only if the author can cut it cheaply. Weigh again on 26 Dec: a synthetic shader on a compile-only RADV, no game measured. If the head changed, re-measure first.
Label: measurement + question, not a blocker.

---
Compile cost, in case it is useful next to the run-time numbers: I compiled a large synthetic compute shader from the #13538 work (16 callees) with RADV, compile only (navi21, Mesa main, no GPU), for e0f1c2036ab merged with main cf49d759856. Medians of 3:

| | peak memory | create time |
|---|---|---|
| main | 1604 MiB | 52 s |
| this PR | 2812 MiB | 80 s |
| this PR without the byte-write probe | 2310 MiB | 56 s |
| this PR with main's `EmitBdaMarkWritten` | 1918 MiB | 64 s |

This is one synthetic shader, not a game. #13538 is about shaders this size running out of memory while compiling, so it may matter there.

AI-assisted: yes.
