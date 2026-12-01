# TODO (in order)

1. **#13538 comment** (COMMENTS.md #2, rewritten around copy_prop_vars): waiting on Stan. Then the Mesa issue (#4), with any result from someone who tries the patch on a title.
   - Add one line once his GTX 1050 kit results arrive.
   - Re-read the live thread just before he posts.
2. **GTX 1050 results** (kit sent 2026-12-01, untested on Windows): read `results.txt` when Stan sends it.
   - If the .exe fails, fix it from what it printed.
3. **Note-loop DontUnroll as a PR?** Held.
   - It is a one-word change. It sits behind the upstream queue (#28235, then #3/#4, then #5), and #22944 removes the loop altogether. Revisit if #22944 stalls or closes.
   - Before any PR, run `agc_driver_bda_device` and the BDA ctest set on it. lavapipe hashes already match.
4. **Mesa issue candidate** (COMMENTS.md #3). Write a minimal repro and check it on current Mesa.
5. **After #28235 merges:**
   - open fork #3 and #4 upstream;
   - then #5, if Stan agrees.
6. **After #28316 merges:** follow up on the WaveLdsScope debt entry.
7. **Daily:** re-check for a new AGC failure on `main`.

Done: per-loop DontUnroll on RADV (2026-12-01; see LOG); Windows `pipeline_cost` kit (2026-12-01); #22944 at 6c246d9 needs no remeasure.
