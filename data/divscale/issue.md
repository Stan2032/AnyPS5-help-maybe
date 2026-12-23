Title: AGC test: agc_driver_f64_div_scale_third_value fails on lavapipe from Mesa 26.1 on (±DBL_MIN rows flushed to ±0)

`agc_driver_f64_div_scale_third_value`, added in #30890 (14 Dec), fails on lavapipe from Mesa 26.1 on, the same way the tests in #28761 did. CI doesn't show it yet: the Linux job's runner had Mesa 26.0.8 when I last checked its logs, where it passes, and the Windows job, which uses lavapipe 26.2.6, only builds the three execution tests in `ANYPS5_AGC_EXECUTION_TESTS`.

On `main` 2f5f0e4 (and 1e45e70 and f8eb506 before it, same results; the test and `Float64Instructions.cpp` are unchanged through 91ea4e5), `GALLIUM_OVERRIDE_CPU_CAPS=avx`, `ANYPS5_REQUIRE_VULKAN=1`:

| lavapipe | result |
|---|---|
| Mesa 25.2.8 | passes, 0 rows skipped |
| Mesa 26.0.8 | passes, 0 rows skipped |
| Mesa 26.2.6 | fails (in the full `^agc_` run and 3 of 3 runs alone) |
| Mesa main | fails |

The failure:

```
v_div_scale_f64 FLOAT_MODE 0x00000000000000b0, IEEE=0 of 0x080fffffffffffff, 0x7fd0000000000000, 0x7000000000000000 is 0x0000000000000000, expected 0x0010000000000000
```

This row depends on denormals, but the test's skip rule doesn't see it. Scaling `0x080fffffffffffff` by 2^-128 gives (2 − 2^-52) × 2^-1023, just below DBL_MIN; round to nearest takes it up to `0x0010000000000000`. A device without `shaderDenormPreserveFloat64` flushes the tiny result to zero first. The rule in `Check` only counts a row as denormal when an operand or the expected value is denormal, and here all four are normal. The mirror row `0x880fffffffffffff` (expected `0x8010000000000000`) fails the same way; the test stops at the first one.

Treating "expected ±DBL_MIN, got ±0" as a denormal row fixes it:

```cpp
const bool flushedToZero = (expected & 0x7fffffffffffffffull) == 0x0010000000000000ull && (actual & 0x7fffffffffffffffull) == 0u;
const bool denormalRow = IsF64Denormal(Triples[tid][0]) || IsF64Denormal(Triples[tid][1]) || IsF64Denormal(Triples[tid][2]) || IsF64Denormal(expected) || flushedToZero;
```

With that change, 25.2.8 and 26.0.8 still pass with 0 rows skipped, and 26.2.6 and Mesa main pass with 36 rows skipped: the 28 rows the existing rule already skips plus 8 new ones, all ±DBL_MIN that came back ±0 (both operands, IEEE 0 and 1, under FLOAT_MODE 0xb0 and 0xf0).

Nothing changes for CI as it runs today; this matters once the Linux runner's Mesa reaches 26.1, or if the Windows job starts building this test.

AI-assisted: yes.
