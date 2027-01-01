DRAFT. Open only after #34602 is merged; rebase on main, rerun, and refresh every number marked (refresh).
Title: fix(shader): split a T# or S# that each lane picks with no branch

### What

A shader can pick a texture or sampler per lane without a branch: `v_cndmask_b32` chooses each descriptor dword, and `v_readfirstlane_b32` or `v_readlane_b32` reads the result, usually inside a waterfall loop. Main refuses it with `GetImageResource dword 0 is not a valid runtime value`. The same choice made with a branch already works, because descriptor webs only start from a Phi.

`SplitDescriptorPhi` now also starts from a T# or S# that the final check would refuse and that is picked or read per lane. The image is read once per choice, and the pick of the lane being read selects the result.

It stays strict:
- **Every choice must be rebuilt** from user data, the SRT and uniform operations. Otherwise the shader is refused, as it is now.
- **Every dword must come from the same lane and the same pick.** Halves read from different lanes are refused.
- **What main accepts keeps its path.** A T# picked by `s_cselect_b32` on user data is still one texture.

Not covered: buffers, image stores and atomics, and a per-lane table read as one of the choices.

### Tested

Linux, Mesa lavapipe 26.2.6, Khronos validation layer loaded, no messages.
- **New cases:** `agc_shader_memory` (plans), `agc_driver_descriptor_web_faults` (8 and 32 lanes) and `agc_driver_waterfall_images` (needs 32 lanes, so it skips on CI; run on a local lavapipe build with 32 lanes). Each fails without the change.
- **Generated shaders, 32 lanes:** (refresh) random choices of 2 to 4 textures, with other data in the registers before, inside branches and loops: every compiled shader gives the right result.
- **Unchanged modules:** (refresh) every shader main compiles in `agc_shader_memory` and in the random sets gives the same SPIR-V, byte for byte.
- **Related tests:** (refresh)

**Not tested:** a title, or a hardware GPU. I found this with generated shaders and do not know of a title that needs it.

### Checklist
(template; Depends on: none once #34602 is in; GPUs tested: Mesa lavapipe 26.2.6 (software) on Linux; AI-assisted: yes)
