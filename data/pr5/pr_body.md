### What
A 32-bit store through a buffer address (`EmitBdaStore`, `EmitBdaWrite`) is emitted twice: once for an aligned address, and once through `write_bda_bytes` for an unaligned one. Each copy looks the address up in the page table, and drivers inline both.

`write_bda_bytes` now also stores an aligned dword, in one pass of its loop, so each store site has one lookup and one call. Unaligned dwords still go byte by byte. Faults, overflow checks and both byte forms from #16571 are unchanged. The dword-by-dword fallback of a multi-dword store goes through the same call.

**The trade-off:** shaders with many such stores compile faster and with less memory, but RADV estimates that the finished shader runs 0.9 to 1.4% slower.

### Tested
**Not tested in a title**, so the summary lines for a performance change are missing. A comparison from a game would help before merging. A shader without these stores compiles to the same module as before. The two title shaders I had (#28515 and one from Watch Dogs: Legion) were also unchanged, on an older `main`. In #13538, dantdmdarealguy tried an earlier version on that title's shaders, which have six such stores: about 5%, within the noise.

Linux, `main` 9576b38e3cf, Khronos validation layer loaded, no messages:
- **235 related tests**, on Mesa lavapipe 25.2.8 and 26.2.6: 201 pass, 34 skip. With `main`'s recompiler, `agc_driver_bda_device` fails, as it should.
- **Same results:** three generated programs write the same memory with and without the change.

**Compile cost.** The shaders are synthetic: the table call from the `SplitTableCallRun` tests, with 8 loads and 4 or 8 stores per callee. RADV for RDNA2 through Mesa's no-op driver shim, runs alternated, medians of 5 (3 for the last row). No run of one side overlaps the other.

| Callees x stores | Pipeline creation, `main` | This PR | Peak memory, `main` | This PR |
|---|---|---|---|---|
| 4 x 4 | 2.2 s | 1.7 s | 239 MiB | 220 MiB |
| 4 x 8 | 3.2 s | 2.2 s | 300 MiB | 254 MiB |
| 8 x 8 | 9.8 s | 6.5 s | 746 MiB | 592 MiB |
| 16 x 8 | 49.8 s | 29.8 s | 2,893 MiB | 2,287 MiB |

**A real card, compile time only:** an earlier version of this change on top of #22944 (merged since), on a GTX 1050 under Windows, four runs each. 4 x 8: 255-262 ms to 213-216 ms. 8 x 8: 498-530 ms to 385-411 ms. 16 x 8: 1,362-1,536 ms to 892-927 ms.

**Run time:** on lavapipe, 20,000 groups of a shader with 8 loads and 8 stores took the same time within the noise (on `main` c2c6d6dda49). Not measured on a GPU.

#32535 edits the same functions to make stores run faster, and keeps both copies of a 32-bit store. Whichever merges second needs a rebase.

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
- [x] GPUs tested: Mesa lavapipe 25.2.8 and 26.2.6 (software) on Linux; GTX 1050 on Windows for compile time only, with an earlier version
- [x] AI-assisted: yes
