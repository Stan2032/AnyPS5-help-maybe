### What

On lavapipe the bindless heap tests are skipped because of a Mesa crash (#29543). The skip covers whole test programs, but only one function still hits the crash, so the other tests can run again:

- **Runs again on lavapipe:** the 14 tests listed under Tested.
- **Still skipped for #29543:** only `RunPointerChainRecordTests`, now its own test `agc_driver_image_table_bindless_pointer_chains`. That skip can go once CI's Mesa has the fix (Mesa MR 45970).
- **Still skipped, with its own reason:** `agc_driver_image_table_lazy_alias`. It expects a draw before present to sample the old data. On lavapipe the texture service refreshes the texture before present, also with `APS5_NO_HOST_IMPORT=1`. I don't know whether the test passes on a hardware GPU on Linux.
- **Split for the 30 s rule:** `--table-reads` and `--table-graphics` took 38 s each on my machine, so `--table-keys` and `--table-pixels` now take part of their cases as two new tests. No case is dropped.

Only test files change. Both skips apply to llvmpipe only.

### Tested

Linux (Ubuntu 24.04, 4 cores), `main` b8ea0822214 merged in, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1` and the validation layer, which reported no `VUID-` message in any run. These are the bindless tests of the three changed programs:

| lavapipe | `main` dcb91e4ab2a | this change |
|---|---|---|
| 25.2.8 | 4 pass, 15 skipped | 20 pass, 2 skipped |
| 26.0.8 | 4 pass, 15 skipped | 20 pass, 2 skipped |
| 26.2.6 (CI's version) | 4 pass, 15 skipped | 20 pass, 2 skipped |

I repeated this to 19 runs in all, varying the CPU features lavapipe may use (`avx`, `avx2`, the CPU's own AVX-512), LLVM 20 and 23 under 26.2.6, and SPIRV-Tools on and off. Every run gave the same 20 passes and 2 skips.

**Is the crash gone from the other tests, or only hidden on my machine?** `agc_driver_bindless_images_heap` crashed on other machines in December (#29543), so a pass on mine is not enough. I built a private lavapipe 26.2.6 that traps whenever a uniform global load runs with no active lane, which is the load that faults in #29543. The 20 tests never trap. `agc_driver_image_table_bindless_pointer_chains`, with its skip lifted, does, and it crashes on the normal 26.2.6.

**Control:** with `BindlessTable::Insert` changed to store slot 0 for every entry, all 14 tests fail, and so do the two new ones.

**Time:** the tests that run again add about 210 s of test time here with `avx`. With up to four tests at once, `agc_driver_image_table_runtime_address_sync` went over 30 s in 4 of the 19 runs (38 s at most); no other test did. Its limit is 60 s.

`python3 tools/check_conventions.py` and `tools/check_skips.py` pass. #29101, #29121, #29123, #29679 and #30801 edit the lines around the skip removed from `BindlessImages.cpp`, so whichever merges second has a small conflict there; dropping the skip and keeping the rest resolves it. #28866 adds to the same test list, where both sides stay. With #28866 merged in as well, its `agc_driver_image_table_bindless_pixel_lanes` also runs on lavapipe and passes. Not tested: hardware GPUs, Windows.

<details><summary>The 14 tests</summary>

`agc_driver_bindless_images_heap`, `agc_driver_heap_draw_pass`, `agc_driver_image_table_bindless`, `agc_driver_image_table_bindless_graphics`, `agc_driver_image_table_bindless_pointers`, `agc_driver_image_table_bindless_stores`, `agc_driver_image_table_layout_only`, `agc_driver_image_table_layout_only_off`, `agc_driver_image_table_lazy_sampler_table`, `agc_driver_image_table_pointer_record_byte_reads`, `agc_driver_image_table_runtime_address`, `agc_driver_image_table_runtime_address_sync`, `agc_driver_mesh_image_table_bindless`, `agc_driver_pointer_vsharp_shared_raw_bindless_table`
</details>

### Checklist
<!-- Rules behind each item: https://github.com/boykopovar/AnyPS5/blob/main/CONTRIBUTING.md -->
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
- [x] GPUs tested: lavapipe only (Mesa 25.2.8, 26.0.8 and 26.2.6) on Linux; no hardware GPU
- [x] AI-assisted: yes
