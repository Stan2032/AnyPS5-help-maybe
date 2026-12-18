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

## Fix verified (17 Dec, local audit/re4)
- Execution: wave64 pixel draw, per-lane buffer_load_dwordx4 idxen T#, s_and_saveexec_b64 descriptor-compare readfirstlane waterfall, image_sample_lz: every pixel correct on lavapipe 25.2.8 and 26.0.8, VVL loaded (2 inserts), 0 VUID, whole agc_driver_image_table_tests rc 0.
- Control: with ResourceTracker.cpp from #28866 7ee54d4 the same draw aborts with RE4's error (ReadFirstLane(CompositeExtractU32x4(LoadBufferU32x4(...)))).
- Soundness: forcing either half of the wave64 mask to all lanes (s_mov_b32 s30/s31, -1 before s_and_saveexec_b64) is still refused.
- ImpliedEqualities/FoldWaterfallDescriptors are #21776's code (1a948a7), not main's -> offer the fix to relativespace2K for #21776 (as with the bindless fix).
- Open questions for RE4: (1) implicit-LOD image_sample with per-lane T# -> #21776 poisons the table (LaneModes) unless all keys select one image: RE4 would get past the abort but could lose those samples; (2) key-only-compare waterfalls over per-lane loaded T# still refused.

## Pushed 17 Dec: fork branch topic/shader-lane-table-wave64-halves (8dcce07), draft fork PR 11 (base = #28866 branch)
- One commit on #28866 7ee54d4: ResourceTracker.cpp (WaveHalfSelect, WordEqualities, ImpliedEqualities waveHalves) + agc_shader_lane_table_wave64_halves (positive + low/high negatives) + ImageTable.cpp RunPixelLaneTableTests (wave64 draw, explicit LOD, records V# stride 32 via new DrawPixelTable tableBufferOverride parameter).
- Verified: with fix 4/4 (agc_shader_memory, agc_shader_lane_table_offset_carry, agc_shader_lane_table_wave64_halves, agc_driver_image_table) on 25.2.8 and 26.0.8, VVL 2 inserts, 0 VUID; without fix the two new tests fail; conventions pass; clean vs main; full ^agc_ 26.0.8 avx 2781/2782 (present_upscale also fails on main).
- The lane-bit reasoning (laneBits/LaneBitWord) is from Stan's #28866 commit, not #21776, so this extends Stan's own PR; options: fold into #28866, or follow-up PR after it merges (like PR 9).
- Next: (1) ask RE4 reporter to test this branch; (2) look at the implicit-LOD LaneModes poison (RE4 pixel shader likely uses implicit LOD); (3) key-only compare form.

## Implicit LOD (LaneModes), 17 Dec experiment (local audit/re4-lod, not pushed)
- #21776 poisons a lane table under implicit derivatives unless every key maps to ONE image record (ResourceMaterializer sharedMode loop compares record codes). Its commit says the intent is "mixed image modes under implicit derivatives"; the emitter switches on the record MODE, so mixed modes diverge.
- Changed the loop to compare modes: wave64 pixel draws with implicit-LOD image_sample through a lane table of 3 same-mode, same-size textures render 0/2048 wrong pixels at LOD 0 and 1, with 4-px stripes (quad-uniform) and 1-px stripes (quads mix images), lavapipe 25.2.8 and 26.0.8, VVL 2 inserts, 0 VUID. Control (record compare) poisons the same draws (LaneModes).
- But agc_shader_memory asserts the record-level fault on purpose: "different records of one mode under an LOD query did not fault" (ShaderMemory.cpp ~8143). So this is relativespace2K's design call; bring as a question with this evidence. Untested: same mode, different sizes in one quad.
- RE4 relevance: if its waterfall samples with implicit LOD and quads/tables hold several textures, #21776 would fault that table (no abort; missing samples).
- Compute wave64 s_and_saveexec_b64 waterfall (RE2 shape, MuteRex): throws without the fix, LANE TABLE with it (probe).
- 17 Dec 15:40: wave64 fix folded into #28866 (fast-forward to 8dcce07, Stan agreed); PR 9 re-verified and pushed as 80bd650.
- Mixed sizes: 64x64 + 32x32 same-mode textures, 4-px and 1-px stripes, LOD 1 and 2: 0/2048 wrong on both Mesas, VVL 0 VUID (mode-level check). Question drafted for relativespace2K (ticket 56).
- LLVM-style waterfall (v_cmp_eq_u64_e64 on descriptor pairs + s_and_b64 + s_and_saveexec_b64, wave64 pixel): LANE TABLE with the fix (probe).

## 18 Dec: one-mode LOD rule folded into #28866 (2bca4de)
- relativespace2K (21776, 7831513319): "You are right about the switch"; "I cannot point to a case your draws miss"; the record check came from CodeRabbit, not a measured failure; prefers a follow-up, not a change to his approved PR.
- B-Howell (28866, 7821648624): wave64 fix works on RTX 4080 SUPER and RDNA2 iGPU (control fails without); mode comparison 0/4096 wrong on both GPUs.
- 2bca4de: ResourceMaterializer compares modes; LaneModes message "one image mode"; ShaderMemory same-mode records no longer fault (float vs integer still do); ImageTable.cpp RunPixelLaneTableImplicitTests (4-px/1-px stripes, same sizes LOD 0-1, 64+32 sizes LOD 1-2). Verified 49/49 on 25.2.8 and 26.0.8 VVL 0 VUID, wf 8/8, control fails both, conventions, full 2782/2783.
