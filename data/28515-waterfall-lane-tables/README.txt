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
