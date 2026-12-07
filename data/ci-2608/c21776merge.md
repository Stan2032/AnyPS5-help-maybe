@relativespace2K #20519 now conflicts with this branch in three places, in case it saves you time: I merged main ff62088 into 9c88547 here: https://github.com/Stan2032/AnyPS5-help-maybe/commit/ab82b457c2d

- `TableColumn`: main added `dynamic`, this branch adds `laneKey` and `implicitDerivatives`. `operator==` compares all three, and the field count in `ShaderDiskCache.cpp` is 23. The plan encoder and decoder already write and read all three in the same order.
- `FormatVersion`: main is at 101 now as well, so the merge sets 102.
- `ShaderMemory.cpp`: both sides only added test functions at the same place, so both are kept.

On lavapipe (Mesa 25.2.8), `ctest -R '^agc_shader_|table|waterfall|disk_cache|bindless'` passes 223 of 224. The one failure, `agc_driver_image_table_bindless`, segfaults the same way on plain main (reported separately). With #28866's two commits on top, both captures (PPSA01859's and Watch Dogs: Legion's, the latter with the nested-join follow-up) still prepare, and `check_conventions.py` passes.

AI-assisted: yes.
