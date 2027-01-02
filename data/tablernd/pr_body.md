**Please do not merge this before #35010.** It builds on that PR's table flags, and until #35010 is merged the diff here also shows its changes. This PR's own change is the last commit. It stays a draft until then.

### What

A float stored to an 8- or 16-bit UNORM or SNORM image is rounded in the shader when the T# is bound directly (#22604, #32272). A store through an image table skips that and leaves the conversion to the driver, because a table's module does not know the format. #22604 and #35010 both list this as not covered. This change gives table stores the same rounding.

What a table store got wrong:
- **Values just above half a step:** 0.3 in an 8_UNORM image is 76.500003 steps, so the bound store writes `0x4d`. Through a table, lavapipe writes `0x4c`.
- **NaN:** the bound store writes 0. Through a table, lavapipe writes the largest value (`0xff` in 8_UNORM).

How a GPU driver converts these values is up to that driver, so the difference can vary. #22604 saw an RTX 3070 store `0x19` for 0.1 in 8_UNORM, where rounding to nearest gives `0x1a`.

The change:
- **Where the format comes from:** the flags word that #35010 uses for the channel class also names the kind in three more bits: none, UNORM8, SNORM8, UNORM16 or SNORM16. `ImageTableAbi::Version` goes from 7 to 8.
- **The store:** applies `QuantizeStoreTexel` with that kind's constants. BY2 and BY4 stores are still refused through a table, so they are not affected.

### Tested

**Setup:** Linux, GCC 13 Release, `BUILD_TESTING=ON`, Khronos validation layer loaded, shader cache off, on `main` 848cce6735e with #35010 at 1e63fb390fe.

**`agc_driver_image_table_store_formats`** (and `_d16`) from #35010 compares every byte of a table store with the bound store. New here: all 12 formats the bound store rounds, with values on and just above half a step, NaN, infinities and out-of-range values, and tables that hold two formats, one or both of them rounded.

| Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8, the same on each | 32-bit stores | D16 stores |
|---|---|---|
| This PR | 292 of 292 match | 76 of 76 match |
| #35010 alone, same test | 262 match, 30 differ | 52 match, 24 differ |

The ones that differ are every comparison of a rounded format. The test itself stops at the first one. No validation messages (`VUID-`) in any run.

**Related tests**, lavapipe 26.2.6: of the 872 tests whose names contain image, table, bindless, store, shader_memory, texture, swizzle, disk_cache or _by, 803 pass, 68 skip and 1 runs into its 30 s limit on this machine. That one is `agc_driver_image_table`. It passes in 39 s when run alone without the limit, and it runs into the limit without this change too. No validation messages.

**Module size:** the finished module of the `image_store` in `agc_shader_memory`'s table registration test goes from 31,956 to 33,269 words (4%), because the store now picks the kind's constants and rounds.

**Not tested:** a title, or a hardware GPU. The reference is this project's bound store, not a PS5. I do not know of a title that shows the difference.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: #35010
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 (software) on Linux
- [x] AI-assisted: yes
