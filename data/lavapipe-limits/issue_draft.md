DECIDED 26 Dec: do not post. #32766 covers layered_array_color_draw; resinfo fails on 26.0.8 only and was not among the runner failures.
HELD DRAFT, written 25 Dec ~10:01 UTC. Not on the page. Hand over 26 Dec at the earliest, after: rerun on newest main, search again, re-read 32026 and 32219, check for a finished CI run.
Gate: need = main's Linux CI job runs ctest on lavapipe; a run that finishes would show failures unrelated to the PR being tested. If nobody could be affected any more (fixed, or tests changed), do not post.

TITLE: test(agc): layered_array_color_draw and image_resinfo_dimension fail on lavapipe

Two execution tests fail on lavapipe on `main` 86495e9, 3 of 3 runs each, because they use something the driver does not have:

| Mesa | `agc_driver_layered_array_color_draw` | `agc_driver_image_resinfo_dimension` |
|---|---|---|
| 26.0.8 | fails | fails |
| 26.2.6 | fails | passes |
| main (27.0-devel) | fails | passes |

- **`agc_driver_layered_array_color_draw`** (cases added in #32026): the three two-sample cases stop with "the device cannot render color with the target's sample count". lavapipe has 1, 4 and 8 color samples, not 2.
- **`agc_driver_image_resinfo_dimension`** (extended in #32219): only the "2D with MIN_LOD 0.99" row stops, with "guest texture descriptor uses a minimum LOD clamp, which needs VK_EXT_image_view_min_lod, or shaderResourceMinLod without graphics pipeline libraries". 26.0.8 does not have the extension.

Both are limits of the test device, not wrong results. I found no finished CI run on `main` to compare with.

A fix that touches only the two test files: skip those cases when the device lacks the feature, as `image_resinfo_dimension` already does for its two-sample rows. With it, both tests pass 3 of 3 on the three versions above, with the validation layer and no errors, and the other cases still run. It is on my fork: `fix/agc-tests-lavapipe-limits` (0fe8391). I have another PR open, so anyone is welcome to take it.

Mesa 25.2.8 has a separate, older problem in the resinfo test (wrong sizes at mip 1 and above), which this does not change.

AI-assisted: yes.

--- evidence map
versions/runs: second_look_2026-12-25.txt. sample counts: vulkaninfo 26.0.8 and 26.2.6 = 1,4,8 (Mesa main too, read 25 Dec ~10:01). 26.0.8 lacks the extension: held_note.md 24 Dec. "the other cases still run": check the case count before and after before handover. Validation layer: VUID=0 but the 25 Dec logs do NOT prove it was loaded (no loader debug); second.sh now prints layer=N, so the claim needs the rerun. Which tests 32026 added vs. older cases: confirm with git blame.
