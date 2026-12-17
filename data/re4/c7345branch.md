A likely cause of this abort: even with #21776 (the waterfall/image-table PR), a wave64 pixel-shader waterfall written with `s_and_saveexec_b64` still fails with "GetImageResource dword 0 is not a valid runtime value" and the same `ReadFirstLane(SelectU32(IEqual32(GetBuiltin…` chain as in your log. The lane-mask proof only handled wave32.

A fix is now part of #28866 (branch `topic/shader-lane-table-observed-loads` of https://github.com/Stan2032/anyps5-help-maybe, which also contains #21776 and merges cleanly with current `main`). A synthetic pixel shader of this shape (per-lane `buffer_load_dwordx4` T#, `v_readfirstlane` waterfall, wave64) now plans as an image table and draws every pixel correctly on lavapipe, and without the change it aborts with your error. I have no PS5 title to run, so I can't tell whether RE4 gets further.

If you, or @MuteRex for RE2 (same error), can build that branch and run the title, the result would show whether this was the blocker. If it still stops, the new error line would point at the next one.

AI-assisted: yes.
