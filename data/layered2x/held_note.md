HELD, not on the page. Earliest second look: 25 Dec.

Finding: `agc_driver_layered_array_color_draw` fails on lavapipe (26.0.8 and 26.2.6, 3 of 3 alone) since PR 32026 merged (24 Dec 12:46 UTC). Three new cases bind a two-sample color target; lavapipe has no two-sample color: "the device cannot render color with the target's sample count". PR 32026 was tested on NVIDIA only (its text: "Not covered: Linux").
Side effect: the file's `Require(failures.empty())` right after them stops every later check in the file on lavapipe.
Fix drafted (fix.diff): skip those cases on exactly that message, as AlphaToCoverage, PackedFloatColorTarget and ImageResinfoDimension do.
It passed on main 16df5d7 + our branches this morning. Main alone: see LOG for the control.
Goes together with the resinfo finding (data/resinfo): one report or one test-only PR for both, not two.
