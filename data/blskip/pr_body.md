### What

On lavapipe the bindless heap tests are skipped because of a Mesa crash (#29543). The skip covers whole test programs, but only one function still hits the crash, so the other tests can run again:

- **Runs again on lavapipe:** the 14 tests listed under Tested.
- **Still skipped for #29543:** only `RunPointerChainRecordTests`, now its own test `agc_driver_image_table_bindless_pointer_chains`. That skip can go once CI's Mesa has the fix (Mesa MR 45970).
- **Still skipped, with its own reason:** `agc_driver_image_table_lazy_alias`. It expects a draw before present to sample the old data. On lavapipe the texture service refreshes the texture before present, also with `APS5_NO_HOST_IMPORT=1`. I don't know whether the test passes on a hardware GPU on Linux.
- **Split for the 30 s rule:** `--table-reads` and `--table-graphics` took 38 s each on my machine, so `--table-keys` and `--table-pixels` now take part of their cases as two new tests. No case is dropped.

Only test files change. Both skips apply to llvmpipe only.

### Tested

Linux (Ubuntu 24.04, 4 cores), SPIRV-Tools on, this branch merged with `main` b8ea0822214, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1` and the validation layer, which reported no `VUID-` message in any run. These are the bindless tests of the three changed programs:

| lavapipe | `main` dcb91e4ab2a | this change |
|---|---|---|
| 25.2.8 | 4 pass, 15 skipped | 20 pass, 2 skipped |
| 26.0.8 | 4 pass, 15 skipped | 20 pass, 2 skipped |
| 26.2.6 (CI's version) | 4 pass, 15 skipped | 20 pass, 2 skipped |

Those runs use `GALLIUM_OVERRIDE_CPU_CAPS=avx`. 26.2.6 gives the same result with the CPU's native features (AVX-512).

**Is the crash gone from the other tests, or only hidden on my machine?** `agc_driver_bindless_images_heap` crashed on other machines in December (#29543), so a pass on mine is not enough. I built a private lavapipe 26.2.6 that traps whenever a uniform global load runs with no active lane, which is the load that faults in #29543. The 20 tests never trap, with `avx` or with native features. `agc_driver_image_table_bindless_pointer_chains`, with its skip lifted, does.

**Control:** with `BindlessTable::Insert` changed to store slot 0 for every entry, all 14 tests fail, and so do the two new ones.

**Time:** the tests that run again add about 210 s of test time here. With four running at once on 4 cores, most runs kept every test under 30 s; the slowest single result was 38 s (`agc_driver_image_table_runtime_address_sync`). Their limit is 60 s.

`python3 tools/check_conventions.py` and `tools/check_skips.py` pass. #29679 edits the lines next to the skip removed from `BindlessImages.cpp`, so whichever merges second has a small conflict there. Not tested: hardware GPUs, Windows.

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
