DRAFT, not for the page yet: it needs #28866 on main first. Numbers marked (refresh) must be measured again on the final base.
Title: fix(shader): prove which lanes loaded a table T# through ifs, loops and wave64

### What

A waterfall loop over per-lane T#s becomes an image table keyed by each lane's buffer index. Lanes that skipped the buffer load still hold an older T# in their registers, so the table is right only if none of them reaches the image. #28866 proves that for some wave32 forms. This replaces that proof with one that also covers:

- the if/else form LLVM writes (`s_and_saveexec`, `s_xor`, `s_or_saveexec`, `s_xor exec`, `s_or exec`), nested as deep as it comes, and the console compiler's `s_andn2`/`s_mov exec` form
- loops that end with an accumulated break mask, and a T# loaded in every pass of a loop
- wave64, one 32-lane half at a time
- `v_cmp` masks combined with `s_and`, `s_or`, `s_xor`, `s_not`, and masks carried in SGPRs

How: EXEC, VCC and SGPR lane masks are boolean functions of each lane's own conditions. Starting at the image read, the check walks the blocks backwards with "a lane is on here but did not load" and replaces each phi by the value of the edge it goes through. If nothing is left when it reaches the entry, no such lane exists. Equal conditions computed twice count as one. It gives up (the shader stays refused, as today) past 65536 steps or 128 nested conditions.

`GuardImplies` in `MaskedSelectEliminator.cpp` and `LaneBitImplies` in `SpirvAluEmitterMath.cpp` were no substitute: the first answers no for any program with a loop, and every waterfall is one; the second knows only ANDs.

### Tested

- `shader_lane_implication` (new, no GPU): (refresh: case counts). 21 deliberate breaks of the proof are each caught.
- `agc_driver_waterfall_images` (new cases: branches and layers at wave32 and wave64, and twins in which a lane can keep an older T#, which must stay refused): passes at 32 lanes on lavapipe; at 8 lanes the plans are checked and the rest skips as before. With #28866's own proof it fails at the first new case.
- Random shaders, compared with an interpreter of the instructions: 3,200 shaders with changed mask instructions: 1,954 right, 1,180 refused, 66 stop with a reported fault (they do with #28866's own proof too: refresh), 0 wrong.
- Plan only: 24,000 random shaders: none accepted in which a lane read a T# it had not loaded; none refused that #28866 accepts; 6,332 more accepted.
- All 361 shaders of `agc_shader_memory_tests` give the same SPIR-V as with #28866's own proof.
- Watch Dogs: Legion's `e001c80100` (recorded request): (refresh) compiles with this, refused with #28866 alone.
- Compile time: (refresh).

### Limits

- Not run on a GPU or in a title. Lavapipe has 8 lanes, so the 32-lane runs used a local Mesa build with 32.
- Still refused: a T# picked per lane from two loads, a T# kept from an earlier pass of a loop, V#s, S#s, stores and atomics, masks changed by arithmetic.
- Where a driver keeps pixel helper lanes out of ballots (AMD on Windows), such a lane can read a null texture; only derivatives are affected. #28866 has the same exposure.

### Checklist
- [x] Depends on: #28866
- [x] AI-assisted: yes
