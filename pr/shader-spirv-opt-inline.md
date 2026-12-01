Branch: topic/shader-spirv-opt-inline (local commit 640f5e12619, based on upstream main 483b81fb5a4). Not pushed: a new branch needs Stan's OK.
Title: feat(shader): inline DontInline helpers under APS5_SPIRV_OPT=inline

### What
- **Mode.** Adds `APS5_SPIRV_OPT=inline`, an opt-in mode of `ValidateAndOptimizeSpirv`.
  - It clears `DontInline` on every function, then runs only `WrapOpKill`, `MergeReturn`, `InlineExhaustive` and `EliminateDeadFunctions`. So the module that reaches the driver has no `OpFunctionCall`.
  - A module that has no calls left (the recompiler optimizes the same compute module a second time) is returned after validation, without running the passes again.
- **Why.** In RADV's `radv_shader_spirv_to_nir`, the `nir_opt_copy_prop_vars` after `nir_inline_functions` runs only when inlining made progress, and it runs before `nir_lower_vars_to_ssa`. That is the pass where the compute modules of upstream issue 13538 run out of memory (Mesa 25.2.8, 26.2.6, main).
  - With no calls left, RADV skips that call.
  - `APS5_SPIRV_OPT=full` does not get there: SPIRV-Tools leaves `DontInline` functions alone. At 16 callees, 661 of 804 calls remain.
- **Who it is for.** It is opt-in, for builds with `ANYPS5_ENABLE_SPIRV_TOOLS`, and meant for Mesa drivers, which inline every call anyway. It is not a default: on NVIDIA the calls are kept on purpose (upstream PR 27811).
- **Tests.** `agc_spirv_optimizer` gains a check: under `inline`, a `DontInline` helper with an early return inside a loop leaves no call; in the other modes it keeps both calls. `inline` joins the modes that `agc_add_spirv_mode_tests` runs every listed suite under.
- **Docs.** The `APS5_SPIRV_OPT` row in `docs/dev/ENVIRONMENT.md` describes the new value.

**Measured** with the synthetic table call from the compute-cost bench (N callees, each with 8 BDA loads and 8 stores), built with `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, through the recompiler (`ComputeCostHarness`, recompile only):

| callees | default: words, recompile, peak RSS | `inline`: words, recompile, peak RSS |
|---|---|---|
| 4 | 22,281, 0.16 s, 114 MiB | 343,276, 1.6 s, 158 MiB |
| 8 | 39,514, 0.45 s, 124 MiB | 689,297, 4.2 s, 213 MiB |
| 16 | 68,321, 1.35 s, 134 MiB | 1,372,692, 16.6 s, 313 MiB |

RADV (Mesa main 2f052e90) through the amdgpu drm-shim as navi21, with the shader cache off, on the 16-callee modules:

| | first `nir_opt_copy_prop_vars` | pipeline creation | peak RSS |
|---|---|---|---|
| default | 3.8 s, +1,305 MiB | 83 s | 3,107 MiB |
| `inline` | 0.2 s, +12 MiB | 79 s | 2,616 MiB |

**Cost.** Most of `inline`'s recompile time is SPIR-V validation of the one large function, which grows about 4x per doubling (`spirv-val`: 0.46 s, 1.3 s and 5.2 s for the three modules). The recompiler validates the module twice. On a module with as many helper calls as the one in issue 13538 (7,279), that could take minutes; I have not measured a title.

### Tested
Ubuntu 24.04.5, lavapipe (llvmpipe, Mesa 25.2.8, LLVM 20.1.2), and RADV (Mesa main 2f052e90) compile only, through the drm-shim. No hardware GPU and no title.
- With `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, every suite registered through `agc_add_spirv_mode_tests` passes in all four modes, 24 of 24:
  - `agc_spirv_optimizer`
  - `agc_driver_constant_store`
  - `agc_spirv13_image`
  - `agc_spirv_dump`
  - `agc_spirv_narrow_constant_store`
  - `agc_split_table_call`
- **Mutation check.** With `AllowInlining` made a no-op, `agc_spirv_optimizer_inline` fails with "APS5_SPIRV_OPT=inline left 2 calls to a DontInline helper with an early return in a loop".
- **Same results.** On lavapipe, the bench's table-call programs give the same output and stored-memory hashes with `inline` as with the default: 1, 2 and 4 callees.
- `python3 tools/check_conventions.py --base upstream/main` and `git diff --check` pass.

Not tested: a title, NVIDIA, AMD's own driver, Intel.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except technical debt and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's technical debt file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: none
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: lavapipe (llvmpipe, Mesa 25.2.8, LLVM 20.1.2), Ubuntu 24.04.5; RADV (Mesa main 2f052e90) pipeline creation only, as RDNA2 (navi21) through Mesa's amdgpu drm-shim; no hardware GPU
- [x] AI-assisted: yes
