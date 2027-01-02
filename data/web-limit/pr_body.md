**Please do not merge this before #PTR_NUMBER.** This PR is built on it and stays a draft until it is merged. Only the last commit, `COMMIT`, is new here.

### What

A shader that keeps reloading a texture along many branches can be refused, because the tracker counts every combination of words the registers could hold.

`main` gives up on a T# or S# at 512 states or 64 combinations. The count includes combinations the shader never builds, such as the first half of one T# with the second half of another. Evergate (PPSA01886, #7459) stops at this limit: the numbers posted there are 39 combinations at the 512th state, and over 64 once the state limit is lifted.

When the limit is reached, the descriptor is now split by its complete reads instead: T#s or S#s whose words all come from consecutive dwords behind one pointer. The image instruction gets one copy per pair of a complete T# and a complete S#, and each lane uses the copy its words came from. A lane whose words come from two reads, or from anything else, records the existing `InvalidDescriptor` fault.

- Shaders below the limit never reach this code.
- `APS5_STRICT_DESCRIPTOR_WEBS` still refuses such shaders.
- Over 64 pairs is still refused, and so is a descriptor with fewer than two complete reads.

**This may not be enough for Evergate.** I do not have its shader. #7459 says some of its words come from buffer reads and lane operations. A path whose words are not plain reads faults if a lane takes it, and the shader could need more than 64 pairs. Someone with the capture would have to try it.

### Tested

**Setup:** Linux, GCC 13 Release, `ANYPS5_ENABLE_SPIRV_TOOLS=ON`, shader cache off, on `main` 848cce6735e with #PTR_NUMBER.

**New cases** in `agc_driver_descriptor_web_faults` and `agc_shader_memory`: TO FILL (what they cover, control, four renderers).

**Generated compute shaders**, lavapipe 26.2.6, without the validation layer. Each reloads whole or partial T#s and S#s along branches and loops, with some of the pointers null. "Refused" counts programs:

| Programs | Refused before | Refused with this PR |
|---|---|---|
| 300, up to 30 reloads | 178 | 7 |
| 180 more, other seeds | 113 | 2 |
| 60, 30 to 50 reloads | not run | 1 |
| 80, at 32 lanes | not run | 1 |

- Every run that only uses complete descriptors and finished gave the right value: TO FILL.
- No run on either build read a wrong texture.
- A run whose words come from two reads faults or is refused, unless the two reads hold the same words.

**Compile time**, one shader, whole process on lavapipe: 40 reloads and 8 samples take 2.9 s (57,461 SPIR-V words), and 150 reloads and 8 samples take 6.7 s (147,595 words). `main` refuses both.

**All graphics and shader tests**, lavapipe 26.2.6, with the validation layer: TO FILL.

**Shaders accepted before:** TO FILL (fingerprints).

**Not tested:** a title, or a hardware GPU.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: #PTR_NUMBER
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: Mesa lavapipe 26.2.6, 26.0.8 and 25.2.8 (software) on Linux
- [x] AI-assisted: yes
