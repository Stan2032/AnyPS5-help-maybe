# Gap lists

Started 1 Jan 2027 (Stan: "never say ready, work out the gaps via files and mental breakdowns and ever single possible variable to any given thing"). For each piece of work: every variable that could change the result, what was tested, and what would prove it wrong. A row is closed only by a run with a log. "Can't here" means this machine can't answer it. Nothing in this file is called finished.

## A. Bindless tests back on lavapipe (`fix/agc-tests-bindless-skip-lavapipe`, dea70d4790a, not opened)
Would be wrong if: any of the 14 re-enabled tests crashes or fails on upstream's CI, or a re-enabled test passes without using the bindless path.

| Variable | Tested | Open |
|---|---|---|
| Main version | 64cfe5f7e26 | main b8ea0822214 holds #28291, a rewrite of the recorder's failure paths: re-run |
| Mesa version | 25.2.8, 26.0.8, 26.2.6 | later Mesa |
| LLVM under 26.2.6 | 20.1.2 (CI's), 23 on an earlier commit of the branch | 23 on the exact commit |
| CPU features | `avx` cap (the usual test setting) | none, avx2, avx512: the code lavapipe generates differs, and the December crash depended on it |
| Crash hidden on this machine | tripwire renderer traps the faulting load with no active lane: 20 tests never trap, the skipped one does | other faulting operations with no active lane (texel fetch, store, atomic) are not trapped |
| SPIRV-Tools | on | off |
| Repeats | single runs per Mesa | flakiness: 10 repeats |
| Load | -j1, -j2 under 30 s; -j4 up to 36.5 s | CI's load is unknown |
| The path is really used | control: image mode forced to 0 fails 8 of 20 | the other 12 pass under that control, so they need another one |
| `lazy_alias` skip | fails on lavapipe for a reason of its own | whether it passes on any Linux GPU: can't here |
| Hardware GPU, Windows, macOS | - | can't here |

## B. #28866, lane tables (27b2255ab55; maintainers will merge main into it)
Would be wrong if: a lane outside the proven set reads a table entry it did not load, or the #28515 shader stops compiling on the new main.

| Variable | Tested | Open |
|---|---|---|
| Main version | its own base 3fd2b29a8c9 | private merge with b8ea0822214: one conflict (a test list in agc_driver_image_table_tests.cmake), building |
| #21199 moved the load's EXEC operand from 4 to 5 | read our diff: it uses `read.written`, never an operand number | the run on the merged tree |
| A load through a TYPE 2 V# keeps the old register value | read: LaneRecords poisons the table when the type is not 0, so it faults instead of sampling the kept T# | no test has such a table; a title that relies on it would fault |
| Lanes per wave on the host | 4, 8, 16 and 32 on lavapipe (32 on a private build); on an RX 6700 XT eudaryon selected 68 tests: none failed, 1 skipped, the same one as on main (31 Dec) | NVIDIA, Intel |
| Guest wave size | 32 and 64 | - |
| The real #28515 shader | compiled on older mains; the last run in the log is from 27 Dec | **the shader file went with the old container (31 Dec; whole disk searched 1 Jan)**, so the new main can't be checked against it. Needs the file again |
| The game itself (PPSA01859) | eudaryon got in-game frames with an early version of the branch (Dec, before #21199 and the other changes since) | the current version: can't here |

## C. PR 9, nested joins (Watch Dogs; dc0af8b20e7, waits for #28866)
Same rows as B. Also open: its shader file was lost too; it does not contain #28866's current head.

## D. #35010, table store channels (250ceb0a1fa, open upstream)
Would be wrong if: a store through a table writes other channels than a direct store of the same T#.

| Variable | Tested | Open |
|---|---|---|
| Formats, DST_SEL, DMASK, D16 | 26 formats, 4 swizzles, 2 masks | the other DMASKs |
| Bindless path | never here: lavapipe skipped those tests | run `--store-formats` with the bindless settings (found through the map, 1 Jan) |
| Hardware GPU | - | can't here |

## E. #33977, header check once (f879e021bba, open upstream)
Open: a title measurement (the label asks for it); its effect on shaders that never use the path is nil by construction, not measured on main b8ea0822214.

## F. #34931, capture tool (498dad30795, open upstream)
Open: a real game, a hardware GPU, Windows with a real console, macOS.

## G. PR 5, one BDA store lookup (4b93525e284, held)
Open: no title shader known that gains. Both real shaders I had showed no change, and both files are lost (see B).

## H. PR 12 and the rounding fix (local, wait for #35010)
Open: main after #35010; bindless path; PR 12's gain on a real shader.
