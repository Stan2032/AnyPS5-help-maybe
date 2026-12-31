### What

#19096 gave `image_store` RDNA2's channel rule for the T#'s DST_SEL, but left stores through an image table on the old mapping, because a table's module reads only descriptor word 3 and not the format. This change gives table stores the same rule.

What a table store got wrong, as #19096 lists for direct stores:
- **Four-channel formats with DST_SEL X,Y,Z,1:** alpha is stored as 0 instead of 1.
- **Two-channel formats with DST_SEL X,Y,Z,W:** (x, y) is stored instead of (x, w).
- **Less usual swizzles** in one-, two- and four-channel formats.

The change:
- **Where the format comes from:** the driver already writes a flags word per table image, with the image's mode. It now also puts `StoreChannelClass` of the T#'s format there, in four unused bits. `ImageTableAbi::Version` goes from 6 to 7.
- **The store:** applies `MeasuredStoreChannels` once, before the switch over the modes, instead of leaving each case on the old mapping.
- **Still on the old mapping:** table stores through the opt-in bindless lookup, whose result carries only descriptor word 3. The debt entry now says that instead of naming every table store.

Rounding of UNORM and SNORM table stores is a separate gap and is not changed here.

### Tested

**Setup:** Linux, GCC 13 Release, `BUILD_TESTING=ON`, Mesa lavapipe 25.2.8, Khronos validation layer loaded, shader cache off, on `main` 000eb56f8f.

**New `agc_driver_image_table_store_formats`** (and `_d16`): stores the same data through a table T# and through a bound T#, and compares every byte. The bound store's rule is the one #19096 measured on RDNA2.
- **26 formats** with DMASK 0xF and 0x5, 32-bit and D16 data.
- **7 one-, two- and four-channel formats** with each of the 14 DST_SEL tuples of `agc_driver_image_store_dst_sel`.
- **Two formats in one table:** two workgroups of one dispatch pick images with different channel counts and DST_SEL.

| | 32-bit stores | D16 stores |
|---|---|---|
| This PR | 260 of 260 match | 52 of 52 match |
| `main`'s recompiler, same test | fails at the first two-channel format (8_8_SINT, X,Y,Z,W) | 52 of 52 match |

**Related tests:** the 755 AGC tests whose names contain image, table, bindless, store, shader_memory, texture or swizzle.
- **This PR:** 670 pass, 79 skip, 6 fail.
- **`main`'s recompiler:** the same 6 fail, plus the new test, plus `agc_driver_image_table` at its 30 s limit (30.02 s; it took 29.25 s with this PR).
- **The 6** are sample, load and resinfo tests on this Mesa version; none stores through a table.
- **Validation:** no messages (`VUID-`) in either run.

**Module size:** the finished module of the `image_store` in `agc_shader_memory`'s table registration test goes from 44,246 to 31,956 words, because the channels are now chosen once instead of in every mode's case.

**Not tested:** a title, or a hardware GPU. No capture I have shows a title that needs this.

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
