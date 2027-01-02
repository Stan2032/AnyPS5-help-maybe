**Please do not merge this before #PTR_NUMBER.** This PR is built on it and stays a draft until it is merged. Only the last commit, `COMMIT`, is new here.

### What

A shader that picks a texture from a list in a buffer is stopped when it does so on a branch.

`s_buffer_load` at an offset computed in the shader gives a T# the tracker does not rebuild. If every path loads its T# that way, the image table code handles it. If only one path does, `main` treats that path as never taken, and a lane that takes it records an `InvalidDescriptor` fault.

That path's T# is now read at dispatch like any other when all of its words come from one such read. It is skipped, together with its sampler, when the branch is not taken, so bad data in the list does not stop a shader that never uses it. Its words are checked before use, as for other paths.

What still does not work:

- **Textures only.** An S# loaded this way still faults when its path is taken.
- **Part of a T#.** A path that takes only some of its words from such a read still faults.
- **The offset** must be known at dispatch. An offset that differs between lanes still faults.
- **Past 64 paths**, these paths are folded as before, so shaders that compile today still do.

Three things change for a path that is taken:

- A T# in the list that names a feature the recompiler does not support is now refused by name instead of faulting.
- A list behind an unmapped pointer now faults at the load, even if the T# is replaced before it is used.
- Such a path is no longer dropped, so it costs as much to compile as one with a plain load. With 60 of them and 8 samples a shader compiles to 81,926 SPIR-V words instead of 8,961 (80,598 if the 60 paths use plain loads).

### Tested

**Setup:** Linux, GCC 13 Release, `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, shader cache off, on `main` 848cce6735e with #PTR_NUMBER.

**New cases** in `agc_driver_descriptor_web_faults`, one shader with a fixed T# on one path and a T# from a buffer on the other:

- Path taken: reads the right texture, also with two samples, with two such branches, and with the V# itself loaded from memory. An undefined record, a record of rubbish, an unmapped buffer, or halves from two offsets fault.
- Path not taken: the other texture is read, with no fault, whatever the buffer holds: an undefined or unsupported record, rubbish, an offset past its end, an unmapped buffer, an unsupported sampler, or a V# behind a null pointer.
- Past 64 paths: compiles, and the path that does not use the buffer still works.
- I removed each check of the new code once, and the test failed each time.
- It passes on lavapipe 26.2.6, 26.0.8 and 25.2.8 at 8 lanes and on a 32-lane build, without validation errors.

**Generated compute shaders**, lavapipe 26.2.6, without the validation layer: 260 programs, 2,559 runs (60 of the programs at 32 lanes), the same ones on #PTR_NUMBER and on this PR. They load whole or partial T#s and S#s by pointer or from a buffer along branches and loops.

| Runs that only use complete descriptors (1,284) | #PTR_NUMBER | This PR |
|---|---|---|
| Right texture | 980 | 1,052 |
| Stopped | 174 | 116 |
| Refused | 130 | 116 |
| Wrong texture | 0 | 0 |

- All 116 runs still stopped sample with an S# read at a computed offset. The 116 refused ones are over the limit of 64 combinations or 512 states, or have no path that can be rebuilt. No program is newly refused.
- No run that gave a value before stops now. With rubbish, random words, null or unmapped pointers on the paths, two more kinds of run change: a load through an unmapped buffer now faults (see above), and two runs that sampled random words as a T# are refused or fault.

**All graphics and shader tests**, lavapipe 26.2.6, with the validation layer: TO FILL.

**Shaders accepted before:** I compared the final SPIR-V of every program in five existing tests, with and without the last commit. All 494 are identical (`agc_shader_memory` 363, `agc_driver_image_table` 76, `agc_driver_waterfall_images` 18, `agc_driver_descriptor_web_faults` 26, `agc_driver_guarded_descriptor_source` 11).

**Not tested:** a title, or a hardware GPU. #7459 says Evergate uses reads of this kind. I do not have its shader.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: #PTR_NUMBER
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 (software) on Linux
- [x] AI-assisted: yes
