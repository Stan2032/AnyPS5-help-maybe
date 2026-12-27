### What

The three `agc_driver_pipelined_dma*` tests sometimes fail on a busy machine with `pipelined DMA: a queued 64 KiB copy of memory nothing writes does not answer a read inside its destination`.

The HTILE section, added in #32762, ends with `AgcDriverWaitIdle_nid_postfix()`. The draw queue's worker runs an item first and removes it from the queue afterwards, so the last item can still be counted when that wait returns. The next section waits for two outstanding items, counts the leftover one, and asks for the stored bytes before its own copy is queued.

The section now ends with `WaitForEmptyQueue()`, as #32825 did for other sections of this test. Only the test file changes.

### Tested

Linux (Ubuntu 24.04), `main` e746e62bd5a and this change on it, 150 runs of each test, four at a time on four cores, with `ANYPS5_REQUIRE_VULKAN=1`, `ANYPS5_NO_SHADER_CACHE=1` and `GALLIUM_OVERRIDE_CPU_CAPS=avx`:

| | main | this change |
|---|---|---|
| `agc_driver_pipelined_dma` | 20 of 150 fail | 0 of 150 fail |
| `agc_driver_pipelined_dma_draw_pipeline` | 15 of 150 fail | 0 of 150 fail |
| `agc_driver_pipelined_dma_plan_verify` | 15 of 150 fail | 0 of 150 fail |

All 50 failures are the check quoted above.

To confirm the cause I printed the queue's outstanding count at the start of the 64 KiB section (not part of this PR) in 150 more runs of `plan_verify` on `main`. The count was 1 in 13 runs, and 10 of those failed. It was 0 in the other 137, and none of those failed.

The validation layer was requested, but these tests start no Vulkan instance, so it had nothing to check. `python3 tools/check_conventions.py` passes. Not tested: Windows.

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
- [x] GPUs tested: none, these tests start no Vulkan instance
- [x] AI-assisted: yes
