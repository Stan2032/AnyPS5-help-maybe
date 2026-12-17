# RE4 / RE2 (#7345) — findings, 17 Dec

Error on main (Oct): GetImageResource dword 0 is not a valid runtime value; chain ReadFirstLane(SelectU32(IEqual32(GetBuiltin), CompositeExtractU32x4(LoadBufferU32x4(GetBufferResource(ReadConst(GetSrtResource)), GetInterpolationParameter, ...))), Phi(...)).

Probe (data/re4/probe.patch; ShaderMemory --re4-probe) on #28866 7ee54d4 (= #21776 7093dff + our 2 files), through GetResourcePlan + full Recompile + spirv-val:
- idxen per-lane T# loads keyed by an interpolated attribute, wave32-encoded loops: LANE TABLE in pixel wave32 and wave64 (readlane, readfirstlane, V# from user data or SRT memory). spirv-val clean.
- byte-offset (offen) per-lane T# loads: throw in pixel and compute (TryMakeLaneTableColumn requires idxen). Not RE4's chain (RE4's key is in the index slot).
- **wave64-encoded s_and_saveexec_b64 waterfalls (v_cmp_eq_u32_e64 into SGPR pairs + s_and_b64) throw RE4's exact error**, with RE4's chain shape ReadFirstLane(SelectU32(IEqual32(GetBuiltin…)…)). Wave64 v_cmpx loops and wave32 saveexec loops pass.
- Cause: FoldWaterfallDescriptors calls ImpliedEqualities(condition, WaveSize()==32). For wave64 the lane bit is ((SelectU32(LaneId<32, low, high) >> (LaneId&31)) & 1) != 0 with high = AND of Ballot(...) component 1; laneBits=false, so no equalities, so no fold.
- Fix (local audit/re4 50727e4): for wave64, take that split word, collect equalities from the low word's component-0 ballots and the high word's component-1 ballots, keep only those proven in both halves (sound: each lane's bit implies its own half's ballot conditions; ignored conjuncts like loop phis only weaken the proof). After it: all descriptor-compare wave64 variants plan as lane tables and compile.
- Still failing (not RE4's form): per-lane T# load + key-only compare (needs 'equal keys imply equal T#').
- Execution test (ImageTable.cpp RunPixelLaneTableTests, wave64 pixel draw, key = base + ((x>>2)&1), per-lane buffer_load_dwordx4 idxen, readfirstlane descriptor-compare saveexec loop, image_sample, pixel check): threw RE4's error before the fix; rerun after fix pending.
