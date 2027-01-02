### What

A shader can be stopped because of a texture or sampler pointer it never follows.

The debt file says a flat SRT read through a null or unmapped pointer faults only if the program executes it. That did not hold for a T# or S# chosen by control flow. The tracker rebuilds the words of every candidate at the image read, each with its own pointer check, so an empty pointer on a path that was not taken still raised the fault and stopped the shader.

A word that only some paths load is now checked where the program loads it, and its copies at the image read are not checked again. A word that is loaded on every path to the image read keeps its check there. The choice is made per word and per image read.

One difference to expect: a path that loads its descriptor through a bad pointer now faults at that load, even if it then skips the image read.

### Tested

**Setup:** Linux, GCC 13 Release, `BUILD_TESTING=ON`, shader cache off, on `main` 848cce6735e.

**New cases** in `agc_driver_descriptor_web_faults`: paths that each load their T# or S# through their own pointer, with the pointers of the other paths null. Without this change the test fails: the shader faults at address 0 on a path it does not take. With it, the test passes on Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 at 8 lanes and on a local 32-lane build, with the Khronos validation layer loaded and no messages.

**Generated compute shaders**, lavapipe 26.2.6: up to 8 pointers per shader, behind branches and loops, run with different pointers set to null. The same 37,996 runs on both builds. Runs where the shader only follows good pointers:

| | Right | Stopped | Refused |
|---|---|---|---|
| `main` | 9,970 | 4,836 | 238 |
| This PR | 14,806 | 0 | 238 |

- No run gave a wrong value, on either build.
- In 8,539 more runs the shader uses a texture from a null pointer. None of them finished as if the pointer were good.
- The refusals are the same messages and counts on both builds.

**Shaders main already compiles:** TO FILL (fingerprints on today's main)

**All graphics tests**, lavapipe 26.2.6: TO FILL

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
