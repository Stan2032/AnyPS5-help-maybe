### What

A compute job can be refused with `descriptor source N reads inaccessible 0x0 at pc P, which no flat SRT slot records`, although the shader never runs the load it complains about.

When the recorder captures a job it follows the branches it can evaluate and leaves out loads that are skipped (#8295). The structurizer can copy an image access onto each path that reaches it. The branch that picks the copy is then a flag the recorder cannot evaluate, so every copy counts as reached. A copy's T# or S# can name a load from a block that was skipped. If that load's pointer is null or unmapped, the capture finds a fault that no slot records and refuses the job.

A descriptor read through a skipped load is now zero and leaves no fault. A load that runs through a bad pointer is recorded as before, and a fault nothing accounts for still throws.

### Tested

Linux, GCC 13 Release with `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, Mesa lavapipe 26.2.6, on `main` 9e9091600fc. The Khronos validation layer was loaded for the tests, with no messages, but not for the generated programs.
- **New cases:** `agc_srt_failed_values` (a skipped and a taken load, each recorded and not recorded by its slot) and `agc_shader_memory` (a feature branch with its own sampler pointer). Both fail without the change.
- **All graphics and shader tests** (names starting with agc, shader, ir, spirv, scalar, gcn, image or amd): of 4,102, 3,798 pass, 292 skip, none fail, and 12 ran into their time limit while this machine was also building. Those 12 pass when run alone; `agc_driver_image_table` needs 40 s here, over its 30 s limit, as it does on `main`.
- **Generated programs**, compute, on `main` d851e6531fd: 1,500 random programs with up to 8 pointers, branches and loops, some of the pointers null, 27,042 runs. Main refuses 27 runs with this message, this PR none. 51 programs picked because main refuses them, 8 settings each: main refuses 223 of the 408 runs, this PR none. No run gave a wrong value. Both still stop shaders for a null pointer on a path they did not take; that is a separate fault on `main` and not changed here.
- **Other renderers:** the five capture tests (`agc_srt_failed_values`, `agc_srt_tape_operations`, `agc_shader_memory`, `agc_shader_memory_coherent_atomic_loads`, `agc_driver_descriptor_web_faults`) also pass on lavapipe 26.0.8 and 25.2.8.

It only happens in programs of a middling size, where the structurizer can afford some copies but not all: the new test program is refused from about 170 to at least 500 instructions, not at 120 or 1,000.

**Not tested:** a title, or a hardware GPU. I found this with generated shaders and do not know of a title that hits it.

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
- [x] GPUs tested: Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 (software) on Linux
- [x] AI-assisted: yes
