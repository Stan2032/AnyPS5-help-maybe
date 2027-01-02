### What

A shader can be stopped because of a texture or sampler pointer it never follows.

The debt file says a flat SRT read through a null or unmapped pointer faults only if the program executes it. That did not hold for a T# or S# chosen by control flow. The tracker rebuilds the words of every candidate at the image read, each with its own pointer check, so an empty pointer on a path that was not taken still raised the fault and stopped the shader.

A word that only some paths load is now checked where the program loads it, and its copies at the image read are not checked again. A word that is loaded on every path to the image read keeps its check there. The choice is made per word and per image read.

One difference to expect: a path that loads its descriptor through a bad pointer now faults at that load, even if it then skips the image read.

### Tested

Linux, Mesa lavapipe 26.2.6, Khronos validation layer loaded, no messages.
- **New cases** in `agc_driver_descriptor_web_faults`: [TO FILL after the rerun on today's main]. They fail without the change.
- [TO FILL: full graphics run on today's main]
- **Generated programs** (up to 8 pointers, branches, loops; unused pointers empty): with good pointers wherever the shader follows one, main stops 3,469 of 10,540 runs and this PR none. No run gave a wrong value, and none that follows an empty pointer finished as if it were good. [RECOUNT for this PR alone on today's main; refused runs listed apart]
- **Shaders main already compiles:** of 361 plan-test programs, 360 come out identical. The other one differs only in where the check stands.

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
- [x] GPUs tested: Mesa lavapipe 26.2.6 (software) on Linux
- [x] AI-assisted: yes
