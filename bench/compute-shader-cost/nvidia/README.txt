Pipeline creation cost on an NVIDIA (or any Windows) GPU
=========================================================

What it measures: how long the GPU driver takes to compile one AnyPS5 compute shader
(vkCreateComputePipelines), and the process's peak memory while it does. Nothing runs on the GPU.

The modules are the same synthetic table-call programs used for the RADV numbers: N callees, each with
8 global loads and 8 global stores (config N_8_1). The preinl modules are much larger; that is expected. Labels:
  main    upstream main 76d0a4a7dcd
  pr5     main + one write lookup per 32-bit store (fork PR #5)
  u_note  main + DontUnroll on note_bda_write's probe loop
  p22944  upstream PR #22944 at ac8141c76cc
  preinl  main with every helper inlined before the driver sees it (no function calls)

How to run:
  1. Unzip anywhere.
  2. Double-click run.bat (or run "run.bat full" in a terminal to include 16 callees).
  3. Send back results.txt.

pipeline_cost.exe adds a random comment-like string to each module before compiling, so the driver's
own shader cache cannot serve a pipeline from an earlier run. Pass -k to turn that off.
If every line says "vkCreateComputePipelines failed", run:  pipeline_cost.exe modules\main_4_8_1.spv -w 0
and send that output too.
