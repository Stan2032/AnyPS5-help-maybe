# Prototype: AGC f64 denormal-flush probe and D16 sticky bit (for 28761)

Local only. Worktree /home/user/proto-denorm, branch proto/agc-denorm-flush-probe, commit e0cae438257 on upstream main 64386d72c5d. Patch: agc-denorm-flush-probe.patch (git am). Not pushed: pushing a fork branch needs Stan's OK.

## Change
- DepthConvert.comp, roundedShift shift==32: `sticky = (low << 1u) != 0u` (was `(low & 0x7fffffffu) != 0u`). Same value on every device, and it avoids the lavapipe 26.1+ miscompile (data/lavapipe-daz-miscompile/).
- New tests/execution/Float64Denormals.hpp: `KeepsFloat64Denormals(device)` is true if the target declares float64DenormPreserve; otherwise it runs a 3-lane v_mul_f64/v_add_f64 probe with denormal in and out and checks the bits.
- Five f64 tests (output_modifier_zero, arithmetic_nan, div_scale, fma, trig_preop) skip a mismatched f64 result only when the probe says the device flushes and a denormal is among the operands or the expected value. The integer path of arithmetic_nan stays strict.
- div_scale's summary line now reads "skipped, the device flushes f64 denormals ...", so tools/check_skips.py accepts it (it rejected the old "N device-dependent results were not checked").

## Results (3 Dec 2026)
- The 7 tests (the 6 from 28761 plus add_mul), shader cache off:
  - 25.2.8: all pass, 0 skips.
  - 26.2.6 and Mesa main 3305d8e9d (+!45313/!45970): all pass; div_scale and fma report Skipped. Skipped results: output_modifier 6, arith_nan 8, trig_preop 22 (add_mul 54, unchanged).
- check_skips.py --job linux on the junit files: accepted on all three.
- Validation layer 1.4.363.1 on all three: loaded for all 7 tests, 0 VUID lines.
- check_conventions.py and check_test_registration.py: pass.
- Mutations (each reverted):
  - A corrupted normal result fails on both 25.2.8 and 26.2.6 (trig_preop, arith_nan).
  - A corrupted denormal-row result fails on 25.2.8, which shows the probe says "keeps" there, and is skipped on 26.2.6. arith_nan's integer path still catches it.
- Limit: on a flushing device, a lane with a denormal operand is skipped for any mismatch, even one that flushing cannot explain (e.g. a NaN payload). These lanes are still checked strictly on devices that keep denormals.
- Overlap: tools/pr_overlap.py can't run here, because this session has no API access to upstream. Instead, 55 open upstream PRs found by topic search were fetched with git. None of their own commits touches these files. Two hits were an already-merged main commit (4556d13c952), an artifact of the shallow clone.
