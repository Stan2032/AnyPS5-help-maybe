### What

`tools/performance_pair.py` captures one title scene on a pull request and on the `main` commit it is based on, and writes the numbers that remove `perf numbers missing`.

It is for people who own a title and want to supply those numbers for someone's `perf` pull request. `title_run.py --profile performance` captures one build and `performance_compare.py` compares two captures. Today the operator builds both commits, matches the runs and checks by hand that the lines satisfy `pr_labels.py`.

The tool builds both commits (or takes two finished builds), captures them in the order main, change, change, main, and checks each capture as it finishes. It stops when a capture is incomplete, ran another commit, had local changes, or differs in its recorded configuration. `report.md` has a table with the range of each build and every summary line. It calls the check of `pr_labels.py` before writing it. A row says `overlap` when the two ranges overlap.

No title was run with it, and nobody but its author has tried it.

### Tested

@@TESTED@@

Not tested: a title, a GPU, Windows, macOS.

### Checklist
- [x] Based on current `main`; no other open PR implements the same functions
- [x] One topic per PR; follow-ups go in a new PR
- [x] No comments in code except [technical debt](https://github.com/boykopovar/AnyPS5/blob/main/docs/dev/CONVENTIONS.md) and the licence notice of code adapted from upstream (see AGENTS.md)
- [x] Unimplemented paths throw (`NotImplemented_nid_no_patch`); silent stubs are listed under Silent stubs in their library's [technical debt](https://github.com/boykopovar/AnyPS5/tree/main/docs/dev/debt) file
- [x] No notes, investigation `.md` files or images added to the repository (attach them to this PR)
- [x] New third-party code is a submodule built from source
- [x] Generic behaviour, not specific to one title
- [x] Depends on: none
- [x] Fixes: none
- [x] Unblocks: none
- [x] GPUs tested: n/a
- [x] AI-assisted: yes
