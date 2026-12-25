HELD. Not before 26 Dec, after a fresh read of the thread and head (tested head: e0f1c2036ab).
Need: oneandonlydean reported flat_apertures failing and located the path; the reason is not on the thread as far as the page summary shows. The compile cost is not on the thread at all, and it decides whether giant shaders (issue 13538) get worse.
Label: suggestion + measurement, not a blocker (we are not maintainers).
Before handover: ask Stan to paste oneandonlydean's comment word for word if only a summary is readable; check bda_device result (run 3).

---
Two results for e0f1c2036ab merged with main cf49d759856, on lavapipe 26.0.8 and 25.2.8.

**`agc_driver_flat_apertures`**: the 11 parts that run on lavapipe fail, as reported on the RTX 4090; on main they pass. All 11 stop at the same check, before the shader runs: `ProgramStoresThroughAddresses` is true for a `flat_store8` whose high address word is clamped. `SpirvStoreReach::addressLookup` only follows a store pointer that is the lookup call itself, or the call plus a constant. The fast path in `DefineBdaByteWriteFunctions` stores through the probe result merged with zero, plus the byte index, so every byte store counts as a possible guest write. With the probe disabled in that function the 11 pass.

**Compile cost on large shaders**: synthetic compute shader from the #13538 work (16 callees), RADV compile only (navi21, Mesa main), median of 3:

| | peak memory | create time |
|---|---|---|
| main | 1604 MiB | 52 s |
| this PR | 2812 MiB | 80 s |
| without the byte-write probe | 2310 MiB | 56 s |
| with main's `EmitBdaMarkWritten` | 1918 MiB | 64 s |

The run-time gain may well be worth it, but RADV inlines these functions at every store, so the larger mark-written body is paid once per store site.

AI-assisted: yes.
