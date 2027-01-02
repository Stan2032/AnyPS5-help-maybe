### What

A shader that reads its T# or S# from a table fails to compile when the table offset goes through an `s_add_u32`, for example `s_lshl_b32 s16, s16, 5` and then `s_add_u32 s16, s16, 32`:

`GetImageResource dword 0 is not a valid runtime value`

`s_add_i32` in the same place works. `s_add_u32` also writes a carry, so the IR takes the sum out of a pair, and the table matcher only knew the plain add.

With this change the matcher reads both forms as a sum. An offset that is a sum of scaled terms, a join of two paths or a value that a loop steps is now matched the way an offset from `v_readfirstlane_b32` already was: the stride is the largest constant known to divide it, and the offset itself is the key. This also holds for tables read by `s_load`. Bindless shaders keep the rules they have.

Two shapes that compile on `main` and then fault when they run are fixed too:
- a negative constant added to the offset, which gave a table without records
- a sum of two scaled keys loaded from one address with a store in between, which were taken for the same key

An offset with no known multiple is still refused.

### Tested

**Setup:** Linux, GCC 13 Release, `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, shader cache off, on `main` e21252e161d.

**New test** `agc_driver_table_offsets`: TO FILL (controls, versions, 32 lanes).

**New plan cases** in `agc_shader_memory`: TO FILL.

**Hand-written compute shaders**, lavapipe 26.2.6, without the validation layer: TO FILL (92 rows).

**Generated compute shaders**, lavapipe 26.2.6, without the validation layer: TO FILL.

**Shaders `main` already compiles:** TO FILL (SPIR-V).

**All graphics and shader tests**, lavapipe 26.2.6, with the validation layer: TO FILL.

**Not tested:** a title, or a hardware GPU. I found this with small hand-written shaders and do not know of a title that hits it.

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
- [x] GPUs tested: TO FILL
- [x] AI-assisted: yes
