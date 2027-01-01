### What

Some shaders loop so that each lane can read its own texture (a waterfall loop). Main turns such a loop into an image table read, as long as the loaded texel is only used by the lanes the loop selected. It looked for that lane select among the texel's direct users.

When the next instruction writes the same register, such as `v_add_nc_u32 v10, 5, v10` after an `image_load` into v10, `MaskedSelectEliminator` has already dropped the texel's own select. The add is then the direct user, and the shader is refused with `GetImageResource dword 0 is not a valid runtime value`.

`ObservingCondition` now follows the texel through operations that keep each lane's value to itself, up to the select that observes it. Anything else, such as a store, a phi or a read across lanes, still ends the search, and so does passing more than 1,024 values.

### Tested

Linux, Mesa lavapipe 26.2.6, Khronos validation layer loaded, no messages.
- **New cases:** `agc_shader_memory` (an add, a shift, a shift then an xor) and `agc_driver_waterfall_images` (an add). Both fail without the change. The second needs 32 lanes, so it skips on CI; I ran it on a local lavapipe build with 32 lanes.
- **319 related AGC tests:** 262 pass, 56 skip, 1 times out. That one, `agc_driver_image_table`, goes over its 30 s limit on my machine without the change too.
- **Generated loops, 32 lanes:** of 120 random loops that change the texel in place, main compiles 37 and this PR 113. Every result is right.
- **Compile time:** about 0.2 s more at most, on a worst case with 1,000 to 2,000 texture reads feeding one sum.

**Not tested:** a title, or a hardware GPU. I found this with generated shaders and do not know of a title that needs it.

#28866 changes the same file for a different case (lanes that skipped the load). The two pass together in a local merge.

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
- [x] GPUs tested: Mesa lavapipe 26.2.6 (software) on Linux
- [x] AI-assisted: yes
