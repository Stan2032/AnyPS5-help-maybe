DRAFT. Waits for the DST_SEL PR. Re-run and re-measure on that main. Title: perf(shader): convert a table store's texel once instead of in every mode's case

Facts so far (local/pr12-on-fix d9f3f5c348a): 759 tests 673/80/6, no result differs from the DST_SEL fix alone, 0 VUID. Finished store module in agc_shader_memory: 31,956 -> 13,125 words, 69 -> 6 image writes, 879 -> 403 selects. Not measured: a title, driver compile time on hardware. Expected label: perf numbers missing.
