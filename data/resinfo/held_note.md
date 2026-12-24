HELD, not on the page. Earliest second look: 25 Dec. Nobody has been told yet.

Finding: `agc_driver_image_resinfo_dimension` (extended by PR 32219, merged 24 Dec 14:43 UTC) fails on lavapipe 26.0.8 on plain main d89ffa6.
- 26.0.8: one row only, "2D with MIN_LOD 0.99": "guest texture descriptor uses a minimum LOD clamp, which needs VK_EXT_image_view_min_lod, or shaderResourceMinLod without graphics pipeline libraries". 26.0.8 does not list the extension and pipeline libraries are on. With that row left out: exit 0, no wrong answers. The other three MIN_LOD rows pass (MIN_LOD hides a level there, so the query is answered without a view).
- 26.2.6 (has the extension): passes with every row.
- 25.2.8: separate, older problem: 78 wrong per-mip sizes, first "DIM 0 on a 1D T# at mip 1 returned 8x0x0, want 4x0x0". Right on 26.0.8.
- Our branches play no part: main alone fails the same way.
Not known: which Mesa the CI Linux runner uses today (26.0.8 on 4 Dec), and whether main's Linux job is red (24 Dec: latest run queued, the one before cancelled). The PR's table says lavapipe 0 failed, without a version.
Possible fix, not written: skip that row when the device lacks both ways to clamp, with wording check_skips.py accepts ("skipped, the device lacks ...").
Before drafting: repeat on the newest main, search again, re-read 32219, check whether a CI result is readable.
