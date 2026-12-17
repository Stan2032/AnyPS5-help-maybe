A question on the LaneModes fault for lane tables under implicit derivatives (the shared-mode check in `ResourceMaterializer`, and the "different records of one mode under an LOD query" assertion in `ShaderMemory.cpp`): is one image *record* needed there, or would one *mode* be enough?

The emitter switches on the record's mode, so mixed modes do diverge inside a quad. Records of one mode only differ in the NonUniform slot, though. I tried comparing modes instead of record codes (a local change, not pushed). Wave64 pixel draws that sample a per-lane T# with implicit LOD through a lane table (the descriptor-compare `s_and_saveexec_b64` waterfall now covered by #28866) then have 0 of 2048 pixels wrong on llvmpipe 25.2.8 and 26.0.8, with the validation layer loaded and no `VUID-` lines:
- three 64x64 textures in 4-pixel stripes (each quad uses one) and in 1-pixel stripes (each quad mixes two), at LOD 0 and 1;
- a 64x64 and a 32x32 texture mixed the same ways, where each pixel gets its own texture's level.

With the record check unchanged, the same draws are faulted with LaneModes.

This matters for titles like Resident Evil 4 (#7345), whose waterfall is in a pixel shader. If the one-record rule protects a case these draws don't cover (an LOD query, or how the console's waterfall evaluates derivatives), I'd like to know it before proposing anything.

AI-assisted: yes.
