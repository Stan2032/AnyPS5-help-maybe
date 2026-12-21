@Remi-Bon thanks for taking the four commits. CodeRabbit's newest SCC point holds, and here is a fix on top of your head c3aace9: commit 237fa22 on https://github.com/Stan2032/anyps5-help-maybe/commits/test/table-call-merge-callee-scc

- The SCC check followed liveness through the caller only. A callee that reads SCC before writing it also reads the SCC the previous call left behind, which the merged return compares now overwrite. `MergeTableCalls` now decodes each callee and, if any reads SCC on entry, treats every table call site as an SCC read and refuses when SCC reaches one unwritten from a call's return. The liveness pass is factored out as `splitLiveIn`; `calleeRegisterReadAfterCall` uses it unchanged.
- When this can happen: a call that indexes its table through a register needs the `s_lshl_b32` that `FindTableCalls` requires in the call's block, and that writes SCC before every call. So only calls that read a fixed table entry (no per-lane shift) can pass SCC from one callee to the next.
- `agc_split_table_call`: with a callee starting with `s_cselect_b32`, the usual two-loop caller still merges (each loop's shift writes SCC first); two loops that read a fixed entry are refused; the same loops with callees that write SCC first still merge. With the new check disabled, the refusal case merges and the test fails.

Ran on `main` f8eb506 + c3aace9 + this commit, lavapipe from Mesa 25.2.8 and 26.0.8, `GALLIUM_OVERRIDE_CPU_CAPS=avx`: `split_table_call|table_call|request_serializer` 29 of 29 pass on both, validation layer loaded with no `VUID-` lines, `tools/check_conventions.py` passes.

AI-assisted: yes.
