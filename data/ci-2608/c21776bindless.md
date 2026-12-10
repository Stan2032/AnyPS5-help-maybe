@relativespace2K with main's bindless heap on (#20519, `APS5_BINDLESS_IMAGES=1`), this branch's lane tables don't compile. On fde46a7 (lavapipe, Mesa 25.2.8, with the waterfall test's 32-lane gate lowered locally so it runs on 8 lanes):

- `agc_driver_waterfall_images` passes with `APS5_BINDLESS_IMAGES` unset.
- With `APS5_BINDLESS_IMAGES=1`, the first case already fails, also with `--masked-invalid-table-only`: `SPIR-V emission failed: ... opcode=ImageRead reason=has a bindless table handle without its local heap dwords`.

With a local print added to that check in `BindlessColumnOf` (`SpirvImageEmitter.cpp`), the failing column has `laneKey` set, `dynamic` clear, a handle with 8 arguments (the expected width), and no kept heap words (`bindlessHandleWords` has no entry for the handle; 4 are expected). `ResourceMaterializer::BindlessCandidate` and `ResourceTracker`'s `LoweredImage` don't look at `laneKey`, so lane-keyed images are lowered to the heap without the words the emitter needs. This is the same point CodeRabbit raised on #28866 (pullrequestreview-6219823503, around `ResourceTracker.cpp` line 2030).

Two ways out: keep lane-keyed images off the bindless path (check the column's `laneKey` where the image is chosen for lowering), or record the heap words for lane-keyed handles too. I haven't tried either, and bindless is opt-in, so the default path is unaffected.

AI-assisted: yes.
