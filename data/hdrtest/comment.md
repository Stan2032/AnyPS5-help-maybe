@videogamer10293 thanks, that gap was real, and it is closed in f879e02.

`agc_driver_bda_device` now also stores through page tables that have one thing wrong. Each store must fault with `InvalidTable` and write nothing. I removed the conditions of `EmitBdaTableCheck` one at a time, and each removal now fails the test:

| Removed | Case that fails |
|---|---|
| header version | another version |
| range count | too few ranges |
| range size | another range size |
| reserved word | a reserved word |
| alignment of the table's length | a partial last range |

The cases use stores because the test skips its reads on a CPU device, so they also run on lavapipe. The shader code is unchanged since your run, apart from the merge of `main`.

Run on lavapipe 25.2.8 with the validation layer: your `ctest` selection now matches 48 tests; 47 pass and `agc_driver_native_depth_bda_clear` is skipped. No `VUID-` lines. The new cases have not run on a hardware GPU.

On CodeRabbit's point about `BdaContracts.cpp`: other tests cover the call in `EmitProgram`. With it removed, 46 of the 80 BDA, flat, global and scalar tests fail on the same setup; with it, 76 pass and 4 are skipped.

AI-assisted: yes.
