Since #28861 (keep the BDA lookup exit loop rolled) was merged, `agc_driver_flat_apertures_2`, `_4` and `_5` segfault on lavapipe before Mesa 26.2. On main 46ee784, `ctest -R '^agc_driver_flat_apertures(_[2-5])?$'` with `ANYPS5_REQUIRE_VULKAN=1`:

| lavapipe | `_2` | `_3` | `_4` | `_5` |
|---|---|---|---|---|
| Mesa 25.2.8 | segfault | pass | segfault | segfault |
| Mesa 26.0.8 | segfault | pass | segfault | segfault |
| Mesa 26.2.6 | pass | pass | pass | pass |

With only #28861's one line reverted on the same main (`LoopControlDontUnrollMask` back to `LoopControlMaskNone` on the outer lookup loop in `SpirvBdaLookup.cpp`), all four pass on 25.2.8 and 26.0.8.

The crash is in llvmpipe, not in this code: as I reported on #28861 before it was merged, Mesa commit 63b89856 (MR !42620) fixes it, and that commit is in 26.2.x but not in 26.0.8 or 26.1.8. On 4 Dec the CI Linux runner used llvmpipe from Mesa 26.0.8. I can't see main's current CI logs, so I don't know whether its runner has moved since.

Options I can see: skip those three tests on llvmpipe before 26.2, leave the loop unrolled on llvmpipe only, or move the CI runner to Mesa 26.2 or later.

AI-assisted: yes.
