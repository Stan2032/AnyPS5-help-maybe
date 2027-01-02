### What

A shader that loads a texture or sampler on two or more branches gets the wrong one, or is not drawn at all, when the load takes its offset from a user-data register.

- **Wrong sampler or texture, no error.** When two branches load the same S#, they share one path, and that path counts as active only if the first branch runs. If only the second one runs, the shader samples with a blank S#. The same happens when two branches reload only the second half of a T#. Nothing is logged.
- **Not drawn.** For a whole T#, the run-time check reads its words from the copies the tracker makes for planning. A copy of a load at a register offset has no GPU value, so the SPIR-V uses an ID that is never defined. lavapipe then fails `vkCreateComputePipelines` with -13, and a build with SPIRV-Tools refuses the shader.

The check now takes the words the shader itself loaded whenever a copy is for planning only. Paths whose loads sit in different blocks are no longer merged. Without the second part, the first would turn the failed pipeline into a texture that silently reads black.

A load at a register offset on one branch, or on both sides of an if/else, already worked and still does. So do buffers (V#) loaded this way.

### Tested

**Setup:** Linux, GCC 13 Release, shader cache off, on `main` 4e4f7ecbfc1.

**New cases** in `agc_driver_guarded_descriptor_source`, for wave32 and wave64: one S#, one T# and two T#s loaded on two branches, each with neither, either and both branches taken, plus an undefined T# on a branch that is taken and one that is not. They pass on Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 at 8 lanes and on a local 32-lane build, with the Khronos validation layer loaded and no messages.

| Build | Result of the test |
|---|---|
| `main` | `one S# ... branches 2 (wave32): sampled 1.000000, expected 0.000000` |
| Only the check changed | the same wrong sample |
| Only the merging changed | `vkCreateComputePipelines: Vulkan result -13` |
| This PR | passes |

**Hand-written compute shaders**, lavapipe 26.2.6, without the validation layer. 16 shapes with one to three branches, each run with every combination of branches. On `main`, 7 fail with the pipeline error, 1 samples the wrong texture (two branches reload the second half of one T#) and 8 are right. With this PR all 16 are right.

**Generated compute shaders**, same setup: TO FILL random runs.

**Shaders `main` already compiles:** I compared the final SPIR-V of every program in five existing tests, with and without this PR. All 487 are identical (`agc_shader_memory` 363, `agc_driver_image_table` 76, `agc_driver_waterfall_images` 18, `agc_driver_descriptor_web_faults` 19, `agc_driver_guarded_descriptor_source` 11).

**All graphics and shader tests**, lavapipe 26.2.6, with the validation layer and `ANYPS5_ENABLE_SPIRV_TOOLS=ON`: TO FILL full run.

**Not tested:** a title, or a hardware GPU. I found this with generated shaders and do not know of a title that hits it.

**Not covered:** an offset that is itself loaded from memory. Those paths still fault when they are taken, as the debt entry on descriptor web paths describes.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: none
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 (software) on Linux
- [x] AI-assisted: yes
