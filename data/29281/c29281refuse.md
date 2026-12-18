Follow-up on the branch range: commit b93c174 on the same branch makes `MergeTableCalls` refuse instead of throw when a generated branch leaves the 16-bit range, as MarcZX10 and oneandonlydean asked. The shader then takes the unmerged path it takes on `main`.

- The five merge branches go through one range check; the first out-of-range one becomes the refusal reason (`the merged branch from dword 17 to dword 33033 lands out of the 16-bit branch range`), and nothing is thrown.
- `agc_split_table_call`: a two-loop caller padded with 0x8000 `s_nop` between its loops is refused with that reason, with and without the whole-program guard.
- New driver case `--two-sites-far` (the two-site caller with 33,000 `s_nop` after the second site) now ends where `main` ends for that shader, in the linker's own range error, and never reaches the merge's throw.

Ran on `main` 20ef3cb + this PR + the two commits, lavapipe from Mesa 25.2.8 and 26.0.8, `GALLIUM_OVERRIDE_CPU_CAPS=avx`: `split_table_call|table_call|request_serializer` 28 of 28 pass on both, validation layer loaded with no `VUID-` lines, `tools/check_conventions.py` passes. With the fix taken out, the three `agc_split_table_call` variants and the new driver case fail on the throw.

Both commits sit on top of this PR's 124fdc2 and are yours to take: https://github.com/Stan2032/anyps5-help-maybe/commits/test/two-site-table-call-dispatch

The SCC point is still open; I haven't touched it.

AI-assisted: yes.
