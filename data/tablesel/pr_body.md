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

@@TESTED@@

**Not tested:** a title, or a hardware GPU. No capture I have shows a title that needs this.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [ ] Depends on: none
- [ ] Fixes: none
- [ ] Unblocks: none
- [x] GPUs tested: Mesa lavapipe 25.2.8 (software, 8 lanes) on Linux
- [x] AI-assisted: yes
