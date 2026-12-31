DRAFT. Re-run on the main that contains the DST_SEL PR, then replace every number. Title: fix(shader): round normalized stores through an image table

### What

A float stored to an 8- or 16-bit UNORM or SNORM image is rounded in the shader when the T# is bound directly (`QuantizeStoreTexel`, from #22604 and #32272). A store through an image table skips that and leaves the conversion to the driver, because a table's module does not know the format. This change gives table stores the same rounding.

What differs without it:
- **NaN:** on Mesa lavapipe 25.2.8 a NaN stored to 8_UNORM through a table becomes 0xff. The bound store writes 0.
- **Halfway values** depend on the driver's own rounding.

The change:
- **Where the format comes from:** three more bits of the flags word that already carries the store channel class name the kind: none, UNORM8, SNORM8, UNORM16 or SNORM16. `ImageTableAbi::Version` goes from 7 to 8.
- **Unchanged:** table stores through the opt-in bindless lookup, whose result does not carry the flags.

**Cost:** the finished module of the `image_store` in `agc_shader_memory`'s table registration test grows from 31,956 to 33,269 words (4%).

### Tested

Mesa lavapipe 25.2.8, Khronos validation layer loaded, no messages.
- **`agc_driver_image_table_store_formats`** compares every byte of a table store with the bound store. New: the 12 normalized formats with values on rounding ties, NaN and out-of-range values, 32-bit and D16 data, and two tables that mix formats. This PR: 292 of 292 and 76 of 76 (D16) match. Without the recompiler change both fail at the first new format.
- **759 related AGC tests:** 673 pass, 80 skip, 6 fail; without the change 672, 80 and 7. Only the extended test differs. (run before the D16 and mixed cases were added)

**Not tested:** a title, or a hardware GPU.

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
- [x] GPUs tested: Mesa lavapipe 25.2.8 (software, 8 lanes) on Linux
- [x] AI-assisted: yes
