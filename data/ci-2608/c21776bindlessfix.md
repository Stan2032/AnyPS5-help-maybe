Following up on the bindless point: I tried the first option, keeping lane-keyed images off the heap. As one commit on fde46a7: https://github.com/Stan2032/AnyPS5-help-maybe/commit/83340a4ef39

- `ImageResource` gets `laneTable`, which the tracker sets from the column's `laneKey` before the bindless checks. `BindlessCandidate` refuses those images, so they stay on the image-table path.
- The new field goes into the info encoder and `mixBindlessInterface`, whose field-count asserts go to 56, and the disk cache format moves to 104.

On lavapipe (Mesa 25.2.8), with the waterfall test's 32-lane gate lowered locally:
- `agc_driver_waterfall_images` passes with `APS5_BINDLESS_IMAGES=1` at 8 and 16 lanes (validation layer, no `VUID-`), and still passes with it unset. Without the commit, the bindless run fails at the first case as described above.
- `ctest -R '^agc_shader_|table|waterfall|disk_cache|bindless'`: 241 of 242 pass. The failure is `agc_driver_image_table_bindless`, the lavapipe Mesa crash from #29543, which main now skips on lavapipe.
- `check_conventions.py` passes.

It only changes which images take the heap, so lane tables keep working the way they do with bindless off. Take it, adapt it, or do it your own way.

AI-assisted: yes.
