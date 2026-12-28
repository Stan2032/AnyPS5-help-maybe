Adding the evidence from #33522, which was closed as a duplicate of this PR, so that it is kept here.

**Bisect:** a first-parent bisect of `agc_driver_draw_allocations` ends at 56831c31efc, the merge of #27343. Its parent d66624960a7 passes. This narrows the range in the description (#27343 or #32132) to #27343. The four extra allocations are 24 bytes each.

**Three lavapipe versions:** `main` af263de98c3 without and with the same `try_emplace` change, GCC 13.3, Ubuntu 24.04. The 29 tests are `agc_driver_draw_allocations`, `agc_recorder_kept_bytes`, `agc_driver_recorder` and `agc_driver_storage_cache*`.

| lavapipe | `main` | with the change |
|---|---|---|
| 25.2.8 | 28 pass, `agc_driver_draw_allocations` fails | 29 pass |
| 26.0.8 | 28 pass, `agc_driver_draw_allocations` fails | 29 pass |
| 26.2.6 | 28 pass, `agc_driver_draw_allocations` fails | 29 pass |

With the change, the same 29 tests also pass on 26.0.8 with the validation layer (1.4.363.1), with no `VUID-` message.

This is only for the record. Nothing needs to change.

AI-assisted: yes.
