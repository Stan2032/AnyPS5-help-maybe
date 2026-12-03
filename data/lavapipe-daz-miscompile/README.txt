lavapipe from Mesa 26.1 on miscompiles integer code under DAZ (found 3 Dec 2026)

This is why agc_driver_d16_depth_copy fails (one of the six in 28761). It is not the spec-allowed flushing that explains the other five.

Mechanism
- gallivm writes a register inside divergent control flow with a float blend (llvm.x86.avx.blendv.ps.256). The integer value then reaches LLVM as a bitcast from <8 x float>.
- LLVM assumes IEEE denormals, because llvmpipe sets no "denormal-fp-math" attribute. InstCombine therefore folds
  icmp ne (and (bitcast float X), 0x7fffffff), 0  ->  fcmp une X, 0.0
  It does this only when the denormal mode is IEEE. With preserve-sign it emits llvm.is.fpclass instead, which is bit-exact.
  Checked with opt-20 -O2 on a 10-line .ll file.
- Since Mesa 76cdbcb9 (MR 40787, 26.1), compute jobs run with MXCSR DAZ+FTZ (lp_cs_tpool.c). The float compare then reads any word whose bits look like a denormal as 0.0.
- In DepthConvert.comp, roundedShift's shift==32 branch (sticky = (low & 0x7fffffffu) != 0u) is hit by codes 128..255. For code 129, low = 0x807eff7f, so sticky comes out false, ties-to-even keeps quotient 0x8100, and the expected value is 0x8101.
  The d32->d16 path's texel 398 (bits 0x3b008081, low 0x80007f7f) fails the same way.
- Seen in the asm (GALLIVM_DEBUG=ir,asm, MESA_SHADER_CACHE_DISABLE=true): vpsrld $31 for the round bit, then vcmpneqps against zero for the sticky bit.

Evidence (LLVM 20.1.2, Xeon with AVX-512)
- d16.comp/d16.c: standalone Vulkan program with roundedShift + d16ToD24 copied from DepthConvert.comp, codes 127..131, 255..257.
    25.2.8 (Ubuntu): 0 wrong.  26.2.6: code 129 -> 0x8100 (want 0x8101).  26.2.6 + lp_state_cs-denormal-attr.diff: 0 wrong.
  Build: glslangValidator -V d16.comp -o d16.spv, embed as d16_spv.h, gcc d16.c -I<mesa>/include libvulkan.so.1 -lm.
- AnyPS5 agc_driver_d16_depth_copy, run with the shader cache off: it fails on 26.2.6 and passes on 26.2.6 with the diff applied (FTZ/DAZ still on).
  The other five (f16_f64_output_modifier_zero, f64_arithmetic_nan, f64_div_scale/fma/trig_preop_denormal_modes) still fail with the diff, so they are real flushing.
- Simpler shapes do not trigger it: the same test on a loaded value, or after an if/else merge, came out right. It needs the value to be stored into a register by a masked blend and then read in a dominated block, as in roundedShift.
- Rewrites on 26.2.6:
    sticky = (low << 1u) != 0u                        -> correct
    sticky = (low & ((1u << (shift - 1u)) - 1u)) != 0u -> correct
    sticky = low != 0u && low != 0x80000000u           -> still wrong (LLVM folds it to the same pattern)
- Mesa main 3305d8e9d (3 Dec 2026) still sets DAZ in lp_cs_tpool.c, and src/gallium has no denormal-fp-math attribute.
  The GitLab API search (denorm/denormal/FTZ with llvmpipe or lavapipe, issues and MRs) found no report of this.
- Candidate Mesa fix: lp_bld_passmgr-denormal-dynamic.diff, code only with no comments; per Mesa policy, Stan writes any text and adds Assisted-by: LLM. lp_passmgr_run is shared by MCJIT and ORC. Before the passes run, it now marks every defined function "denormal-fp-math"="dynamic,dynamic", for LLVM 17 and later. "dynamic" is right wherever MXCSR may differ (compute KERNEL runs without DAZ, and lp_build_fpstate_set_denorms_zero changes it inside JIT code).
  Tested on Mesa main c44576a80 (3 Dec), LLVM 20.1.2, release build:
    d16 (compute) and d16f (fragment): unpatched 1 wrong each; patched 0 wrong each.
    meson test (31 tests, the llvmpipe lp_test_* included): 31 ok on both.
    AnyPS5 main d36a492374d, agc_driver_d16_depth_copy (no AnyPS5 workaround): unpatched Failed, patched Passed.
    Full ^agc_ sweep (2,358 tests, -j4, AnyPS5 fix branch build): failing sets are the same apart from load flakes. Unpatched only: draw_allocations_draw_pipeline. Patched only: draw_recipe_buffers and draw_recipe_data, the flake 28235 addresses. All three pass 5/5 solo on both. Wall time 528 s unpatched, 517 s patched.
    Common failures, also on 25.2.8: the five f64 tests (Mesa main only), STATE.md's known list, and two tests that need the relinker binary (not built).
  Not built: against LLVM 17 or 18 (same C API) or with LLVM below 17 (block compiled out).
- Fragment shaders hit it too, and on older Mesa. d16f.c/.frag/.vert run the same code once per pixel, writing to an SSBO. Code 129 comes out 0x8100 on 25.2.8, 26.2.6 and main (all LLVM 20.1.2), so it is not only 26.1+ compute. Render threads have run with DAZ for years (lp_rast.c). Build: glslangValidator -V for both stages, embed both as d16f_spv.h, then the same gcc line.
- LLVM versions (opt -O2 on bitcast <8 x float> -> and 0x7fffffff -> icmp ne 0):
    15, 16, 17, 18: no fold, with or without the attribute.
    19, 20: folds to fcmp une without the attribute, and to llvm.is.fpclass with preserve-sign or dynamic.
  So with Mesa's render-thread DAZ, the bug needs LLVM 19 or later. LLVM 17 is the first version that understands "dynamic": constant folding treats it differently from an unknown value. LLVM 15 and 16 treat "dynamic" like any unknown string, as flushing. Only LLVM 20's verifier rejects unknown values.
