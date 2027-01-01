DRAFT. Not decided whether to offer it. Title: fix(shader): plan waterfalls that change the loaded texel in its own register

### What

A waterfall loop that picks its T# per lane is planned as a table read when the loaded texel is only used by the lanes the loop selected. `ObservingCondition` looked for the lane select among the texel's direct users. When the next instruction writes the same register (`v_add_nc_u32 v10, 5, v10` after an `image_load` into v10), `MaskedSelectEliminator` drops the texel's own select, the add is the direct user, and the shader is refused with `GetImageResource dword 0 is not a valid runtime value`.

The search now follows the texel through operations that keep each lane's value to itself, up to the select that observes it. Anything else (a store, a phi, a cross-lane read) still ends the search, and so do more than 1,024 values.

### Tested

Mesa lavapipe, Khronos validation layer loaded, no messages.
- **New cases:** `agc_shader_memory` (add, shift, shift then xor) and `agc_driver_waterfall_images` (add; needs 32 lanes, so upstream CI skips it). Both fail without the change.
- **Random loops, 32 lanes:** of 120 that change the texel in place, main compiles 37 and this PR 113; every result is right.
- **319 related AGC tests, 26.2.6:** 262 pass, 56 skip, 1 times out (`agc_driver_image_table`, over its 30 s limit on this machine, on main too).

**Not tested:** a title, or a hardware GPU. I found this with generated shaders and do not know a title that needs it.
