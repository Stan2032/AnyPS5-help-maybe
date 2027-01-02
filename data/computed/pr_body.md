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
- TO FILL: cost.

### Tested

**Setup:** Linux, GCC 13 Release, `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, shader cache off, on `main` 848cce6735e with #PTR_NUMBER.

**New cases** in `agc_driver_descriptor_web_faults`: TO FILL after the final read of the test.

**Generated compute shaders**: TO FILL.

**All graphics and shader tests**, lavapipe 26.2.6, with the validation layer: TO FILL.

**Shaders accepted before:** TO FILL (fingerprints).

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
