28515: eudaryon's shader_217207ec00_failed.req (3 Dec 2026, wave32 compute, 9788 code words)

Replay (agc_shader_replay) on upstream main d36a492374d: "GetImageResource dword 0 is not a valid runtime value" (the issue's error).
Same with PR 28773 (head 0f8bc86, which keksimusmaximus called 28772), 21745 (1fcf810) and 21776 (0d3317e), each merged into main.

Shape: two waterfall loops over a per-lane T# read from a table of 0x30-byte records with buffer_load_dwordx4 idxen (offsets 0x10 and 0x20), keyed by a per-lane index. The load runs under a predicate W, and the waterfall elects lanes from ballot(W ...) with s_ff1 and v_readlane. The same table is also read with s_buffer_load on a uniform path (pc 0x138c).
main: no support for per-lane T#s (TryMakeTableColumn takes scalar reads only).
21776 (pedro, "run waterfall loops over per-lane T#s through image tables") is the matching feature. It fails here for two reasons:
 1. pc 0x14e4: TryMakeLaneTableColumn rejects because MayHoldDescriptor(others) is true. "others" are the descriptor VGPRs of lanes that skipped the load (loop phis and selects here). Those lanes never reach the sample: the observed condition implies W through the loop phi and ballot(W) masks.
 2. pc 0x166c: the waterfall compares the dwords with v_cmp masks and s_and, so the observed condition is a lane bit of a ballot AND, and ImpliedEqualities (LogicalAnd/IEqual only) finds no equalities. FoldWaterfallDescriptors then skips the image silently.
Patch on top of 21776 (on-top-of-21776-tracker.diff):
 - ObservedLanesLoaded/LanesImply: a wave32 proof that observed implies written, through LogicalAnd, a lane-bit test of a mask, BitwiseAnd of masks, the word-0 extract of Ballot(c), and phis by induction (the consequence's block must dominate the phi's block). Failures are memoized and the search is capped at 16384 steps. It skips the MayHoldDescriptor rejection only when the proof holds.
 - ImpliedEqualities takes lane-bit tests through BitwiseAnd masks to Ballot(c) (wave32).
Result: resource analysis passes; with --prepare the whole shader prepares (1,834,616 SPIR-V words). A full Recompile in replay stops in EvaluateRuntimeSources because a _failed.req holds only the memory read before the original failure (Dispatch.cpp dumps shaderMemory->Regions()). Only a run of the game can check the capture and materialize path.
Tests (on-top-of-21776-tests.diff): StaleSkippedWave32 (PartialWave32 plus the user-data T# in v2..v9 of skipped lanes) and BallotCompareWave32 (PartialWave32 with v_cmp_e64 + s_and_b32 + s_and_saveexec). 21776's StaleWave32 and MaskedStaleWave32 must stay refused.
Same shape is reported in 7345 (RE4), 2715 (Ghost of Yotei), 6191 (search hits; not replayed).

Update 3 Dec, ~17:00 UTC:
- GCN of both loops (llvm-mc gfx1030 on the code): s_ff1, v_readlane x8, v_cmp_eq_u32_sdwa into SGPRs, s_cselect, s_and_b32 chain, s_and_saveexec_b32, image_sample_l. The machine code is the same shape in both loops. The difference is in AnyPS5's IR: loop 1's observing condition folds to LogicalAnd/IEqual, while loop 2's stays as a lane bit of the mask.
- Branch topic/shader-lane-table-observed-loads (local, in worktree /home/user/wt-28515) is 21776's head d0ac694 plus bf86b678752 (fix) and b1dc34761b5 (tests). Its ResourceTracker.cpp and WaterfallImages.cpp are identical to the tested ones. check_conventions passes. Not pushed (needs Stan's OK).
- Analysis-only check (analysis-only-harness.diff; every WaterfallImages case recompiled for a 32-lane target on lavapipe, because lavapipe here has 8-lane subgroups and the test skips):
  with the fix: 8 positive + 2 new accepted (NonUniform); StaleWave32, MaskedStaleWave32, SevenDwords, Outside, Store refused.
  21776 alone: the 2 new refused, everything else the same.
- ^agc_ on 25.2.8 with main d36a492 + 21776 + fix: 2360 tests in 418 s, 9 failures, all known (STATE.md list, depth_fewer_samples, 2 that need the relinker binary). shader_* 16/16.
- Thread facts: keksimusmaximus's first shader was 0x21703e4e00 (PPSA01859). On 1 Dec, 21776 merged into main 836c2a6 still aborted, and oneandonlydean said "that PR does not cover this case".

Final checks before the push (3 Dec, ~17:40 UTC; Stan said "OK to push ... if it's empirically truly ready"):
- Tidy-up: LaneBitWord returns IrValue* (no const_cast) and is computed once. -Wall -Wextra -Wshadow shows 0 warnings in ResourceTracker.cpp (the 36 are in existing headers).
- Each change alone (14 cases, analysis for a 32-lane target): StaleSkippedWave32 needs the prover, BallotCompareWave32 needs the lane-bit equalities. Everything else, PartialWave64 included, is unchanged. The 5 refusal cases stay refused in every variant.
- Execution: with the subgroup gate lowered, agc_driver_waterfall_images passes on lavapipe at 8 lanes (LP_NATIVE_VECTOR_WIDTH=256) and at 16 (512), with the validation layer and 0 VUID. On 21776 alone it fails at StaleSkippedWave32. Wave32 runs dispatch min(32, subgroup) lanes, so lanes 7 and 15 are the skipped ones. PartialWave64 skips below 32 lanes.
- Final code: 173 tests matching table/descriptor/waterfall/lane/shader-memory pass. The .req still passes analysis, and --prepare gives 1,834,616 words.
- Pushed topic/shader-lane-table-observed-loads 907e602 (a56d3280d32 fix, 907e602e9c5 tests, both on d0ac694). Fork draft PR 8.
- Threads re-read before handover: no news on 28515 or 21776 (head d0ac694), and 28235 is still open.

Related captures (3 Dec, read via web-fetch):
- 7345, 2715 and 6191 have no .req attached (reporters withhold game code).
- Watch Dogs: Legion e001c80100 (PPSA01487, wave32, 21872 code words, 2 regions): shader_e001c80100.prepare.zip, attached by Pinos4uro to PR 21345 (Nov 17), https://github.com/user-attachments/files/34959312/shader_e001c80100.prepare.zip. This session can't download it (the proxy refuses user-attachments; Stan can, from his phone). Its chain is ReadLane(SelectU32(INotEqual32(...), CompositeExtractU32x4(LoadBufferU32x4(GetBufferResource(...))), ...)), the same shape as 28515. 21776 head 98d48523d0 (Nov 18) failed on it, and 21776 now lists "Unblocks: PPSA01487". Replay it on main+21776 and main+21776+fix (--prepare: it is a .prepare.req).
- RE4 7345 0x2070b5a700: stage 5 (pixel); the chain is ReadFirstLane(SelectU32(IEqual32(GetBuiltin..), Extract(LoadBufferU32x4(.., GetInterpolationParameter ..)), Phi(..))). Different shape (index from an interpolant, ReadFirstLane). No capture.

Watch Dogs: Legion e001c80100 (Stan uploaded Pinos4uro's shader_e001c80100.prepare.req, 3 Dec ~17:45 UTC; wave32 compute, 21872 words, 8x4x1):
- main d36a492, main + 21776 (d0ac694), and main + 21776 + the pushed commits: all fail with GetImageResource dword 0 at the first waterfall. Here the load predicate W is itself a lane bit of an EXEC mask: laneBit(%27693), where %27693 = (... & Ballot(true)) & Ballot(true).
- Extra rule (wdl-word-rule.diff; local only, not on the branch): a set bit in word M implies laneBit(M). With it the prover succeeds 17/18 times and 17 waterfalls fold. The last one, pc 0x7a08, is nested in an outer loop with W = SelectU1(firstIter, laneBit(M0), laneBit(M1)) && !done, and its loop lanes are exec & ~(doneMask & Ballot(true)). Proving observed implies W needs the contrapositive done => lane in doneMask & exec376, which depends on which lanes were active at the ballots. That is not provable soundly from the IR alone, so I stopped there.
- None of the synthetic variants (load under s_and_saveexec, under an EXEC restored from an SGPR, or behind s_cbranch_execz) needs the word rule: AnyPS5 folds those predicates back to a Bool. They do exercise the prover (21776 alone refuses all three; the pushed commits accept them). They are kept on the local scratch branch tmp/replay-21776 only.
- Decision: the word rule stays off the branch (no test needs it, and WDL still fails with it). The WDL result goes into the 21776 comment as data.
