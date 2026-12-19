Last one, THEMANnt's point (and CodeRabbit's retained one): commit 3ffc8b6 on the same branch checks the call sites before any table is read.

- The checks that need no callees (two or more sites, `s_endpgm` at the end, same table and registers, a one-word `s_swappc_b64` at each site, nothing ending at a site, SCC not live after a site) move from `MergeTableCalls` into `TableCallSitesMergeable`. `MergeTableCalls` calls it first, so its refusals are unchanged.
- `SplitTableCallPartsFor` calls it for a shader with several sites before `ReadTableCallees`, and returns `nullptr` on a refusal, so the first site's table (up to 2048 callees) is no longer read for sites that can't merge.
- `TableCallSitesMergeable` is added to the reviewed list in `core/shader/recompiler/CMakeLists.txt` next to `MergeTableCalls`; the shader cache key check stops the build without it.

In practice this changes the work done and the order, not which shaders run: `main` runs such shaders through the linker, which reads the same tables with a lower target limit, so I found no shader that `main` runs and this PR alone would stop.

Tests: in `agc_split_table_call`, the different-table pair is refused by the site check and the merging pair passes it. The driver ordering itself is not covered by a test. Ran on `main` 00db11f + this PR + the four commits, lavapipe from Mesa 25.2.8 and 26.0.8, `GALLIUM_OVERRIDE_CPU_CAPS=avx`: `split_table_call|table_call|request_serializer` 29 of 29 pass on both, validation layer loaded with no `VUID-` lines, `tools/check_conventions.py` passes. With the site check forced to accept, the three `agc_split_table_call` variants and `--two-sites-scc` fail.

Branch: https://github.com/Stan2032/anyps5-help-maybe/commits/test/two-site-table-call-dispatch

AI-assisted: yes.
