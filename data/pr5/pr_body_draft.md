### What
Every 32-bit store through a buffer address (`EmitBdaStore`, `EmitBdaWrite`) was emitted twice: once for an aligned address, and once through `write_bda_bytes` for an unaligned one. Each copy looks the address up in the page table, and drivers inline both.

`write_bda_bytes` now also stores an aligned dword, in one pass of its loop, so each store site has one lookup and one call. Unaligned dwords still go byte by byte. Faults and overflow checks are unchanged, and so are both byte forms from #16571. The dword-by-dword fallback of a multi-dword store goes through the same call.

### Tested
Not tested in a title or on a GPU. It changes nothing for a shader without 32-bit stores through a buffer address: the two title shaders I have (#28515 and a Watch Dogs: Legion one) compiled to the same code with and without it on an older `main`. dantdmdarealguy tried an earlier version on the #13538 shaders, which have six such stores: about 5%, within the noise.

Linux, Mesa 25.2.8, on `main` c2c6d6dda49:
- 234 related tests on lavapipe with the validation layer: 200 pass, 34 skip, none fail, no `VUID-` lines. With `main`'s recompiler, `agc_driver_bda_device` fails: `a bound V# write of 32 bits has 2 write lookups and 1 byte-loop calls`.
- The measured shaders are synthetic: the table call from the `SplitTableCallRun` tests with 4 or 8 callees, each with 8 loads and the number of stores shown.

| Callees, stores each | Instructions after inlining, `main` | This PR |
|---|---|---|
| 4, 4 | 47,287 | 40,886 (-14%) |
| 4, 8 | 61,934 | 49,135 (-21%) |
| 8, 8 | 124,644 | 99,046 (-21%) |

RADV for RDNA2, through Mesa's no-op driver shim, 8 callees with 8 stores:

| | `main` | This PR |
|---|---|---|
| Pipeline creation, 3 runs | 9.3, 9.4, 11.7 s | 5.3, 6.0, 6.4 s |
| Peak memory | 745 MiB | 591 MiB |
| Machine code | 738,000 bytes | 557,100 bytes |
| RADV's latency estimate | 319,094 | 322,475 (+1.1%) |

RADV estimates the finished shader 1 to 1.4% slower in the three sizes I tried. On lavapipe, 20,000 groups of a shader with 8 loads and 8 stores took the same time within the noise (medians 794, 798 and 824 ms on `main`; 767, 797 and 891 ms here), and both wrote the same memory.

#32535 edits the same functions to make stores run faster. It keeps both copies of a 32-bit store, so whichever merges second needs a rebase.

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
