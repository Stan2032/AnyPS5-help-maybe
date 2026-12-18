New commit COMMIT follows up relativespace2K's reply on #21776 about the LaneModes fault: a lane table under implicit derivatives now has to select one image *mode*, not one image record. The emitter switches on the record's mode, so mixed modes still fault; textures of one kind only differ in the NonUniform slot.

Tested on Linux with llvmpipe from Mesa 25.2.8 and 26.0.8, validation layer loaded, no `VUID-` lines:
- `agc_driver_image_table` (new case): wave64 pixel draws sample through a lane table with implicit LOD, in 4-pixel stripes (one texture per quad) and 1-pixel stripes (two textures per quad), with same-size textures and with a 64x64 and a 32x32 texture; every pixel holds its own texture's level.
- `agc_shader_memory`: different records of one mode under an LOD query no longer fault; float and integer records still fault with LaneModes.
- With the old record check, the new draws fault and both tests fail.
- RESULTS_LINE
- `tools/check_conventions.py` passes, and the branch merges cleanly with `main` MAIN.

@B-Howell, thank you for running the wave64 change and the mode comparison on the RTX 4080 SUPER and the RDNA2 iGPU; your 0 of 4096 is the hardware side of this.

AI-assisted: yes.
