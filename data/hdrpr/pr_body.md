### What

Since #32760 every BDA lookup calls `bda_table_count`, which checks the page-table header on the first call and keeps the result in Private variables. RADV ignores `DontInline` and inlines the function at each lookup, so a large shader gets many copies of the check.

This checks the header once in the entry block and stores the count, or `BdaTableInvalid`. The lookups only load it. A bad table still records `InvalidTable` before any other reason. The header is now read in every invocation of a shader that has lookups, also when none of them runs.

`BdaContracts.cpp` now also requires that no function other than the entry point checks the header. On `main` that check fails.

### Not tested in a title

**I have no title to capture, so there are no summary lines here and I make no claim about frame times.** Please do not merge this before someone has compared a title scene on `main` and on this branch, as in the [Performance report](https://github.com/boykopovar/AnyPS5/blob/main/.github/ISSUE_TEMPLATE/performance.yml) form. If you can, please post the two `aps5-summary.jsonl` lines here and I will add them to this description. A title with large compute shaders on an AMD GPU would show the most.

### Compile cost

The compute shader attached to #28515, compiled by RADV (Mesa 2f052e90bf, NAVI21, compile only, through the drm-shim). `main` does not compile this shader yet, so all three columns are `main` e746e62bd5a with #28866 and a follow-up to it merged:

| | #32760 reverted | main | this change |
|---|---|---|---|
| CPU instructions to compile (cachegrind) | 23.42 G | 25.13 G | 23.13 G |
| peak memory | 190.0 MiB | 200.6 MiB | 183.4 MiB |
| instructions in the final shader | 102,129 | 104,096 | 99,245 |
| RADV's latency estimate | 145,201 | 216,843 | 180,816 |

The latency estimate stays above the one from before #32760. I do not know whether that shows on hardware. For a second title shader (Watch Dogs: Legion) the module is identical with and without this change.

### Tested

Linux (Ubuntu 24.04), `main` 034e5fe0530 and this change merged onto it, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1`, `GALLIUM_OVERRIDE_CPU_CAPS=avx` and the validation layer (1.4.363.1). 214 BDA, buffer, flat, scalar, shader-memory, recompiler, mesh, tessellation and indirect tests:

| lavapipe | main | this change |
|---|---|---|
| 25.2.8 | 193 pass, 21 skip | 193 pass, 21 skip |
| 26.0.8 | 193 pass, 21 skip | 193 pass, 21 skip |
| 26.2.6 | 193 pass, 21 skip | 193 pass, 21 skip |

The layer was inserted in both runs, with no `VUID-` message in either. With the shader change taken out and the new check kept, `agc_driver_bda_device` fails: `a function called by the BDA lookups checks the page-table header`.

`python3 tools/check_conventions.py` passes. Not tested: hardware GPUs, Windows, a title.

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
- [x] GPUs tested: lavapipe only (Mesa 25.2.8, 26.0.8 and 26.2.6) on Linux; no hardware GPU. RADV (RX 6800 through the drm-shim) for compile cost only, nothing ran on it
- [x] AI-assisted: yes
