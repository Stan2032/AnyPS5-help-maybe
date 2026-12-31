### What

`tools/performance_pair.py` captures one title scene on a pull request and on the `main` commit it is based on, and writes the numbers that remove `perf numbers missing`.

It is for people who own a title and want to supply those numbers for a `perf` pull request, their own or someone else's. `title_run.py --profile performance` captures one build and `performance_compare.py` compares two captures. Today the operator builds both commits, matches the runs and checks by hand that the lines satisfy `pr_labels.py`.

The tool builds both commits (or takes two finished builds), captures each four times in an alternating order, and checks each capture as it finishes. It stops when a capture is incomplete, lacks a file of the title catalog, ran another commit, had local changes, or differs in its recorded configuration. `report.md` has a table with the range of each build and one summary line of each, and `summaries.txt` holds all lines. The tool calls the check of `pr_labels.py` before writing the report.

A table row says whether the two ranges are separate or overlap. Separate ranges can still be chance: for two equally fast builds that happens in 33.3% of comparisons with two captures each and 2.9% with four, if the captures are independent. The report states the figure.

`title_run.py` clears its runtime directory each time it starts, so no capture sees the saves of an earlier one. A title that needs a save gets it through `--titles` and `--content`; `GAME_TESTING.md` shows how. Eight captures start the title 16 times, because each has a warm-up run.

No title was run with it, and nobody but its author has tried it.

### Tested

Ubuntu 24.04, Python 3, on `main` 695d2848be9.

- `performance_pair` in CTest: 27 cases pass. One runs the whole tool on Linux with `title_run.py`, `performance_compare.py`, `pr_labels.py` and `trace_digest.py` unchanged, and a fixture title that writes a native summary and trace. One feeds it a library built from another commit, which it rejects before the third capture. One passes a save file to all four captures, and stops after the first when the file is missing.
- Fourteen edits that each remove a check or change a rule make at least one case fail.
- A two-present summary line written by the driver itself (`agc_summary_cpu_time_tests busy-window`, no GPU work), repeated under two commits, passes the capture checks, and its report passes the label check.
- Windows Python 3.12.10 and Git 2.56.1 under Wine 9.0: 24 cases pass and the 3 Linux cases are skipped, with a long temporary folder. I left out the `git submodule update` call there, because Git's shell hangs in Wine; the fixtures have no submodules.
- `pr_labels`, `performance_compare` and `performance_csv` pass. `python3 tools/check_conventions.py` passes.

Example, with a real pull request and a package that holds no real executable:

```sh
python3 tools/performance_pair.py PPSA00001 --games games --pull 33977 --trace-frames 3:2 --warmup-seconds 5 --seconds 20 --scene fixture --cmake-arg=-DCMAKE_C_COMPILER_LAUNCHER= --out out
```

It fetched c54c8578913e, picked its merge base 4ccdec672f04, fetched the submodules and built both in 56 minutes on 4 cores, using 6.1 GB. Both `libSceAgcDriver.prx` files hold their own commit. The relinker then refused the package, and the tool stopped with the path of its log. A second run reused both builds and reached the same point in 34 seconds. After this run I shortened the source folder names for Windows, added the gcc, g++ and Python options from `BUILD.md`, and changed the checks around it (saves, merge base, deleted source folders). I repeated the configure step with the new options, not the builds.

Report from the fixture title, two captures of each build:

| ms, median (range) | main 1f8bcb25df03 | change bce5dacc00ad | Change | Ranges |
| --- | ---: | ---: | ---: | --- |
| Mean frame interval | 20.00 (20.00 to 20.00) | 10.00 (10.00 to 10.00) | -10.00 (-50.0%) | separate |
| GPU busy per present | 5.00 (5.00 to 5.00) | 5.00 (5.00 to 5.00) | +0.00 (+0.0%) | overlap |

Not tested: a title, a GPU, macOS, and on Windows itself nothing, including the build.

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
