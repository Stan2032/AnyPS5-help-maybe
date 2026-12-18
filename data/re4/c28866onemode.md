New commit 2bca4de follows up relativespace2K's reply on #21776 about the LaneModes fault: a lane table under implicit derivatives now has to select one image *mode*, not one image record. The emitter switches on the record's mode, so mixed modes still fault; textures of one kind only differ in the NonUniform slot.

Tested on Linux with llvmpipe from Mesa 25.2.8 and 26.0.8, validation layer loaded, no `VUID-` lines:
- `agc_driver_image_table` (new case): wave64 pixel draws sample through a lane table with implicit LOD, in 4-pixel stripes (one texture per quad) and 1-pixel stripes (two textures per quad), with same-size textures and with a 64x64 and a 32x32 texture; every pixel holds its own texture's level.
- `agc_shader_memory`: different records of one mode under an LOD query no longer fault; float and integer records still fault with LaneModes.
- With the old record check, the new draws fault and both tests fail.
- The 49 tests whose names start with `agc_shader_memory`, `agc_shader_lane_table`, `agc_shader_disk_cache`, `agc_driver_image_table` or are `agc_driver_waterfall_images` pass on both Mesas, and the waterfall test with its 32-lane gate lowered passes 8 of 8 (bindless on and off, 256 and 512-bit vectors).
- Full `^agc_` on 26.0.8 with `GALLIUM_OVERRIDE_CPU_CAPS=avx`: 2782 of 2783 pass; `agc_driver_present_upscale` fails only because my own 26.0.8 build has no window-system support.
- `tools/check_conventions.py` passes, and the branch merges cleanly with `main` 20ef3cb.

@B-Howell, thank you for running the wave64 change and the mode comparison on the RTX 4080 SUPER and the RDNA2 iGPU; your 0 of 4096 is the hardware side of this.

AI-assisted: yes.
