@milescoviello on which emission path gives the compares against 1 and 4–7: I traced it in the one large compute shader I have a capture of (#28515's, PPSA01859), on main 18c21ba with #28866 so that it compiles.

- `APS5_LOG_PIPELINE_BUILD_START` logs the module that goes to `vkCreateShaderModule`, after materialization has turned the specialization constants into constants and `SpecializeSpirv` has folded them.
- For an image that isn't in a table, `RuntimeImageSwizzle` returns the dst_sel as a specialization constant in compute shaders (the runtime read is only used for fragment shaders built as pipeline libraries, `registration` in `Recompiler.cpp`). Each image read then picks a channel with `RuntimeSwizzledComponent`: 5 compares and 5 selects per component.
- The prepared module has 20,997 compares against 1/4–7, and 20,292 of them are on those specialization constants. With every specialization constant frozen at its default and `SpecializeSpirv` run (the capture can't fully materialize, its memory is incomplete), 690 remain.
- 672 of those 690 come from image-table reads, where the selector comes from the table entry at runtime: 84 decodes in the formatted read path (6 compares each) and 56 in the depth path (3 each).

So in a logged module the 1/4–7 compares should be mostly table-image swizzles, the path this PR changes. I couldn't build this PR together with #28866 here (it conflicts with main in `SpirvImageEmitter.cpp`), so I haven't measured how many of them it removes.

AI-assisted: yes.
