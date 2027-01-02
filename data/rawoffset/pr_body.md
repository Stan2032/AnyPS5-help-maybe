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

**Generated compute shaders**, same setup. 230 shaders that reload T#s and S#s on branches, whole or in part, about a third of the loads at register offsets. The table counts the 1,164 runs in which the sampled T# and S# are each loaded whole through valid pointers, so a sampled value is the only right answer:

| | Right | Wrong texture or sampler | Pipeline error | Fault, no sample | Refused |
|---|---|---|---|---|---|
| `main` | 295 | 2 | 472 | 195 | 200 |
| This PR | 662 | 0 | 0 | 254 | 248 |

- Every run that is right on `main` is still right.
- The runs that fault are a separate bug, which `main` also has for loads at fixed offsets: the check also follows pointers that only skipped branches load. With my fix for that one added as well, all 254 are right. It is a separate PR.
- Every refusal is the existing limit, "more than 64 distinct descriptors". 9 of the 230 shaders newly reach it, after the pipeline error on `main`, because paths that used to be merged now count separately.
- I also ran 150 of the shaders with a descriptor list that is null, unmapped, out of range or filled with rubbish. No run that is right on `main` stops being right.

**Shaders `main` already compiles:** I compared the final SPIR-V of every program in five existing tests, with and without this PR. All 487 are identical (`agc_shader_memory` 363, `agc_driver_image_table` 76, `agc_driver_waterfall_images` 18, `agc_driver_descriptor_web_faults` 19, `agc_driver_guarded_descriptor_source` 11).

**All graphics and shader tests**, lavapipe 26.2.6, with the validation layer and `ANYPS5_ENABLE_SPIRV_TOOLS=ON`: of 4,102 tests, 3,801 pass, 292 skip and none fail. 9 went over their time limits while the machine was busy. All 9 pass when run alone, but `agc_driver_image_table` (55 s) and `agc_driver_image_table_packed_by` (32 s) still need more than their 30 s on this machine.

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
