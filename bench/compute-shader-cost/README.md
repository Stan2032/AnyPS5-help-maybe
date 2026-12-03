# Compute shader cost bench

Tools for measuring what an AnyPS5 recompiler change does to the compile cost of compute shaders, without a game.
They were built for upstream issue [#13538](https://github.com/boykopovar/AnyPS5/issues/13538) (table-call compute
programs whose SPIR-V is too big for drivers to compile). They work for any change to the SPIR-V the recompiler emits.

It measures four things:
- **Size the driver sees.** Drivers inline every helper function, even `DontInline` ones, so emitted word counts hide most of the cost. `inlined_size.sh` inlines and optimizes a module, then counts instructions.
- **lavapipe compile time and memory.** Pipeline creation (NIR) plus the LLVM compile at the first dispatch.
- **RADV compile time and memory with no AMD GPU.** RADV runs through Mesa's amdgpu drm-shim. It only compiles; nothing executes.
- **Same results.** The program's output and the memory it stores into are hashed, so two recompiler versions can be compared.

The test programs are synthetic table calls: the waterfall `s_swappc_b64` caller from the `SplitTableCallRun` tests, linked to N generated gfx1013 callees. Each callee does K `global_load_dword` and a `global_store_dword` after every S-th load. A configuration is written `N_K_S`, for example `16_8_1`.

## Requirements
- A configured AnyPS5 build directory (default `<repo>/build`; set `BUILD` to change it), Linux, lavapipe and the Khronos validation layer as in `docs/dev/BUILD.md`.
- `llvm-mc` with gfx1013 support, `spirv-opt`, `spirv-dis` and `spirv-val` (SPIRV-Tools), `python3`.
- For RADV: the system RADV driver (`mesa-vulkan-drivers`), `libdrm-dev`, `glslang-tools`, `ninja`, and network access to archive.mesa3d.org for the Mesa source.

Results and builds go to `work/` next to this file (set `WORK` to change it).

## Comparing a branch with main
```sh
cd bench/compute-shader-cost
git checkout main            && ./build_harness.sh main
git checkout my-branch       && ./build_harness.sh branch
cfgs="4_8_2 4_8_1 8_8_1 16_8_1"
./emit_modules.sh main $cfgs && ./emit_modules.sh branch $cfgs
for c in $cfgs; do echo "$c $(./inlined_size.sh work/modules/main_$c.spv) $(./inlined_size.sh work/modules/branch_$c.spv)"; done
./check_hashes.sh main branch 1_8_1 2_8_1 4_8_2     # output and stored memory must match
./lavapipe_ab.sh main branch 4_8_1 4_8_2           # cold lavapipe compile, alternating runs
radv/build_drm_shim.sh                               # once; prints the shim path
radv/radv_compare.sh navi21 main branch $cfgs        # RADV pipeline creation, RDNA2
radv/radv_compare.sh gfx1201 main branch $cfgs       # RDNA4
./ctest_ab.sh main branch                            # store/BDA/memory ctest subset with validation, per library
```
The harness loads `libSceAgcDriver.prx` from its label's folder, so each label is a pair of harness and library.
`ctest_ab.sh` reuses the test binaries in `BUILD` and swaps only the library.

## Things that will mislead you
- **lavapipe compiles LLVM at the first dispatch and caches it on disk.** The scripts set `MESA_SHADER_CACHE_DISABLE=true`; without it, a second run takes milliseconds.
- **Don't estimate a change by stubbing a helper.** `stub_void.py` and `stub_return_zero.py` empty a function, but a constant result makes everything after it dead, so the saving is overstated. On 30 Nov a stubbed lookup suggested −50% RADV memory; the real change saved nothing.
- **lavapipe executes a load with a lane-uniform address even when its branch is not taken** (`visit_load_global` in Mesa's `lp_bld_nir_soa.c` emits it unmasked). A null pointer in an untaken branch then crashes it, while real GPUs are fine. This is likely why the GPU-only BDA tests skip CPU devices.
- **RADV through the shim only compiles.** AnyPS5's own Vulkan device crashes under it, because its startup probes dispatch work. So `radv/pipeline_cost` builds the pipeline from the SPIR-V alone, with a layout reflected from the module.
- **Time varies up to 2x run to run on a shared machine** (10.9 s and 26.8 s for one module). Peak memory moves about 3%. Repeat and alternate the runs you report.
- **A driver's own shader cache can serve a repeated module.** `pipeline_cost` adds a random `OpSourceExtension` to each module unless given `-k`.

## Mesa's `copy_prop_vars` after inlining (the stage where #13538's titles run out of memory)
`mesa/copyprop-trace-25.2.8.patch` (apply to Mesa 25.2.8 and rebuild RADV) adds two things:
- `COPYPROP_TRACE=1` prints, for each `nir_opt_copy_prop_vars` call, its time, its peak-RSS change, the per-if/loop write sets (`WRITTEN`), and the hash-table entries cloned at ifs and loops (`CLONES`).
- `RADV_SSA_BEFORE_INLINE=1` runs `nir_lower_vars_to_ssa` before `nir_inline_functions`.

`mesa/radv-ssa-before-inline-main.patch` is that reorder as a plain change against Mesa main.

`mesa/nested_vs_flat.py N nested|flat` writes a GLSL compute shader with N branches calling one helper, as an else-if chain or as sequential ifs. Compile it with `glslangValidator -V --target-env vulkan1.3`.

What these showed on 2026-12-01 (16 callees x 8 loads + 8 stores, navi21 through the drm-shim):
- The first call after inlining costs 2.7 s and +1,271 MiB on Mesa main (+1,417 MiB on 25.2.8).
- It is quadratic: every if and loop clones a table with one entry per function temporary written so far. Those are spirv_to_nir's `phi`, `loop_break`, `loop_continue` and `return_tmp` temporaries, times the inlined copies.
- With the reorder: 0.29 s and +69 MiB.
- lavapipe built with the same reorder in `vk_nir.c` gives the same output hashes and the same ctest results (246 of 248, with the 2 failures known on main).

## Files
| file | what it does |
|---|---|
| `gen_callees.py` | writes N gfx1013 callees (assembled with `llvm-mc`) to a program file |
| `ComputeCostHarness.cpp` | the harness: decode the caller, find and link the table call, recompile, write SPIR-V, prebuild, dispatch twice, report time, RSS and hashes. `BENCH_SPIRV_ONLY=1` stops after writing SPIR-V, `BENCH_PIPELINE_ONLY=1` after pipeline creation, `BENCH_PAGED=1` also builds the StorePages variant, `BENCH_SPIRV_IN=file.spv` builds a given module instead |
| `build_harness.sh LABEL` | builds the harness for the current checkout (it is copied into `tests/execution` only for the build) |
| `emit_modules.sh`, `inlined_size.sh`, `function_sizes.sh` | SPIR-V output and size |
| `lavapipe_ab.sh`, `check_hashes.sh`, `watch.sh` | lavapipe timing, result hashes, RSS watchdog |
| `radv/build_drm_shim.sh`, `radv/pipeline_cost.cpp`, `radv/radv_compare.sh` | RADV compile cost without an AMD GPU |
| `radv/build_pipeline_cost_windows.sh`, `nvidia/run.bat`, `nvidia/README.txt` | `pipeline_cost.exe` (MinGW, needs only the driver's vulkan-1.dll) and a kit to measure a Windows GPU: zip the .exe, `run.bat`, `README.txt` and a `modules/` folder from `emit_modules.sh` |
| `mesa/copyprop-trace-25.2.8.patch`, `mesa/radv-ssa-before-inline-main.patch`, `mesa/nested_vs_flat.py` | measuring Mesa's `copy_prop_vars`, and the proposed reorder |
| `ctest_ab.sh` | the same ctest selection against two libraries, with validation-error counts |
| `clear_dont_inline_one.py IN OUT NAME` | clears `DontInline` on one named function only, so `spirv-opt --inline-entry-points-exhaustive` inlines just that helper (add `--merge-return` for helpers with early returns in loops) |
| `clear_dont_inline.py`, `stub_void.py`, `stub_return_zero.py` | SPIR-V edits used by the size tools and for experiments |

First used for [Stan2032/AnyPS5-help-maybe#5](https://github.com/Stan2032/AnyPS5-help-maybe/pull/5), one write lookup per 32-bit BDA store. Its description has the numbers.

## Which variables survive to the post-inline lower_vars_to_ssa (2 Dec)

`mesa/lvssa-trace-main.patch` (on Mesa main 2f052e90) prints, with `LVSSA_TRACE=1`, every variable `nir_lower_vars_to_ssa` lowers (`LVSSA var=... stores=... blocks=...`), and per call the phi-builder lookups, dominator-walk steps and cached entries (`LVSSA_DONE`). With `RADV_SSA_BEFORE_INLINE=1` (radv-ssa-before-inline patch), on the table-call modules:

| callees | post-inline vars | blocks | lookups | walk steps | create, peak |
|---|---|---|---|---|---|
| 4 | 385 | 11,810 | 2,550 | 7,660 | 3.0 s, 209 MiB |
| 8 | 769 | 23,824 | 5,870 | 17,296 | 9.6 s, 637 MiB |
| 16 | 1,537 | 47,312 | 14,814 | 42,328 | 55.3 s, 2,588 MiB |

At 16 callees the leftovers are 1,536 `return_tmp` (created by `nir_inline_functions`, one per inlined call of a value-returning helper; 1 to 4 stores each) and one former `Private` global (385 stores). The walks stay at about 3 steps per lookup, so on these modules this pass is cheap; the real 0x1ac4 program's runaway in it is not reproduced here.

### Shapes that do not reproduce the post-inline runaway (3 Dec)

`mesa/gen4.py D K CALLEVERY LOOP [PRIV]` writes a nested-if shader in the style of the Mesa 16737 generators: D levels with K diamonds each, a `DontInline` uint(uint) helper with an early return called in every CALLEVERY-th diamond, an optional run-time loop around the nest, and PRIV `Private` variables stored in every diamond and read at the end. Results on Mesa main 2f052e90 + `RADV_SSA_BEFORE_INLINE=1` + `LVSSA_TRACE=1`, navi21 drm-shim, post-inline `nir_lower_vars_to_ssa`:

| D, K, calls, loop, Private | blocks | lookups | walk steps | create, peak |
|---|---|---|---|---|
| 100, 10, 1,010, no, 0 | 6,361 | 3,030 | 3,030 | 113 ms, 40 MiB |
| 100, 10, 1,010, yes, 0 | 6,366 | 3,030 | 3,030 | 135 ms, 40 MiB |
| 100, 10, 1,010, yes, 16 | 6,366 | 38,598 | 58,022 | 442 ms, 85 MiB |
| 200, 10, 2,010, yes, 16 | 12,666 | 76,798 | 115,422 | 1.36 s, 219 MiB |

So many `return_tmp`s, deep nesting, an enclosing loop and `Private` globals written everywhere all stay linear and cheap. The real 0x1ac4 runaway (Tamalero, 13538) needs something these lack; `lvssa-trace-main.patch` on the real program would show it.
