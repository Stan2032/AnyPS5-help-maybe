# TODO (in order)

1. **Per-loop DontUnroll on RADV.** Measure u_note, u_search and u_page against `main` at 8_8_1 and 16_8_1.
   - If one lavapipe-safe loop carries the gain, try it on a branch.
   - Then run the lavapipe hashes, `agc_driver_bda_device` and the BDA ctest set.
   - Open a fork draft PR only if it holds up.
   - Check whether it still helps on top of #22944, which removes the note loop.
2. **#13538 comment** (COMMENTS.md #2). Finish it once item 1 settles.
3. ~~Remeasure #22944 at 6c246d9~~: not needed, that push changed only tests.
4. **Mesa issue candidate** (COMMENTS.md #3). Write a minimal repro and check it on current Mesa.
5. **After #28235 merges:**
   - open fork #3 and #4 upstream;
   - then #5, if Stan agrees.
6. **After #28316 merges:** follow up on the WaveLdsScope debt entry.
7. **Later:** a Windows build of `pipeline_cost` so Stan's GTX 1050 can give NVIDIA numbers.
