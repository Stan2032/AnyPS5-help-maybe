**Please do not merge this before #34602.** It builds on that PR's change to descriptor webs, and until #34602 is merged the diff here also shows its changes. This PR's own change is the last three commits. It stays a draft until then.

### What

A shader can pick a texture or sampler per lane without a branch: `v_cndmask_b32` chooses each descriptor dword, and `v_readfirstlane_b32` or `v_readlane_b32` reads the result, usually inside a waterfall loop. Main refuses such a shader with `GetImageResource dword 0 is not a valid runtime value`. The same choice made with a branch already works, because descriptor webs only start from a Phi.

`SplitDescriptorPhi` now also starts from a T# or S# that is picked or read per lane and that the final check would refuse. The image is read once per choice, and the pick of the lane being read selects the result.

It stays strict:
- **Every choice must be rebuilt** from user data, the SRT and uniform operations. Otherwise the shader is refused, as it is now.
- **Every dword must come from the same lane and the same pick.** Halves read from different lanes are refused.
- **A lane number that is loaded twice counts as two lanes**, because the shader may have overwritten it in between. CodeRabbit found that the first version treated them as one and could sample with the wrong sampler.
- **What main accepts keeps its path.** A T# picked by `s_cselect_b32` on user data is still one texture.

Not covered, and still refused:
- buffers, image stores and atomics;
- a per-lane table read as one of the choices;
- a choice written by both sides of an if/else whose registers held other data before.

### Tested

**Setup:** Linux, GCC 13 Release, `BUILD_TESTING=ON`, shader cache off, on `main` 30c88dff335 with #34602 at 224e155b2a2.

**New cases** in three tests. Each test fails without this change, with the refusal above:

| Test | Lanes | With this change |
|---|---|---|
| `agc_shader_memory` (the plans) | no GPU work | passes |
| `agc_driver_descriptor_web_faults` | 8 and 32 | passes |
| `agc_driver_waterfall_images` | 32 | passes; skips at 8 lanes, so it skips on CI |

The 8-lane runs are Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8. The 32-lane run uses a local lavapipe build with 32 lanes. The Khronos validation layer was loaded in all four, with no messages (`VUID-`).

**Generated shaders, 32 lanes:** 1,560 compute shaders that pick their texture in 22 ways, wave32 and wave64, some inside an if or a loop, some with other data in the registers before. The same shaders on both builds:

| | Right | Refused | Wrong |
|---|---|---|---|
| `main` with #34602 | 195 | 1,365 | 0 |
| This PR | 943 | 617 | 0 |

No shader that compiled before is refused now. The 617 are:
- 216 with a per-lane table read as one of the choices;
- 215 with halves read from different lanes;
- 162 with an if/else over registers that held other data;
- 24 wave64 loops over a single per-lane table read, which is not a choice between textures and which this PR does not touch.

**Shaders that compiled before are unchanged:** the SPIR-V is the same, compared by hash, for all 483 programs that both builds compile in `agc_shader_memory`, `agc_driver_image_table`, `agc_driver_waterfall_images` and `agc_driver_descriptor_web_faults`, and for 44 generated ones.

**Related tests**, lavapipe 26.2.6 at 8 lanes, validation layer loaded: of the 886 tests whose names contain descriptor, waterfall, image, sampl, shader_memory, texture, srt, bindless, lane, resource or heap, 801 pass, 84 skip and 1 runs into its 30 s limit on this machine. That one is `agc_driver_image_table`. It passes in 34 s when run alone without the limit, and it runs into the limit without this change too. No validation messages.

**Not tested:** a title, or a hardware GPU. I found this with generated shaders and do not know of a title that needs it.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: #34602
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 (software) on Linux
- [x] AI-assisted: yes
