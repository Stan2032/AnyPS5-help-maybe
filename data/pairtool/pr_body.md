### What

`tools/performance_pair.py` captures one title scene on a pull request and on the `main` commit it is based on, and writes the numbers that remove `perf numbers missing`.

It is for people who own a title and want to supply those numbers for a `perf` pull request, their own or someone else's. `title_run.py --profile performance` captures one build and `performance_compare.py` compares two captures. Today the operator builds both commits, matches the runs and checks by hand that the lines satisfy `pr_labels.py`.

The tool:

- checks the package, the window, the needed programs and files, and the terminal before the build;
- builds both commits, or takes two finished builds with `--builds`;
- captures each four times in an alternating order, and repeats an incomplete capture once. The report names it, so a crash stays visible;
- stops when a capture ran another commit, had local changes, or differs in its recorded configuration;
- writes `report.md`, with a table of the ranges and one summary line of each build, after the check of `pr_labels.py` accepts it.

A table row says whether the two ranges are separate or overlap. Separate ranges can still be chance: for two equally fast builds, each row is separate 2.9% of the time with four captures each, if the captures are independent. The report states the figure.

`title_run.py` clears its runtime directory each time it starts, so no capture sees the saves of an earlier one. `--saves <directory>` starts every capture from a copy of `_sd/` and `_sd_mem/`. `title_run.py` refused files under `_sd_mem`; that root is now allowed.

No title was run with it, and nobody but its author has tried it.

### Tested

Ubuntu 24.04, GCC 13.3, 4 cores, Mesa lavapipe 25.2.8.

**Real builds.** #33977 merged onto `main` 1a5365d358dd, through the tool:

```sh
python3 tools/performance_pair.py PPSA00001 --games games --candidate header-on-main --trace-frames 200:300 --warmup-seconds 5 --seconds 20 --rounds 2 --scene fixture --out out
```

It built both in 72 minutes on a machine that was also busy with other work, using 6.2 GB. Each `libSceAgcDriver.prx` holds its own commit. An earlier run on the pull request's own base, 97b4ee3324d5, stopped because that commit does not compile with GCC 13.3 (fixed on `main` by 7dd84f06bf); since then the message names the build that failed.

**Captures by the real driver.** I have no title here, so a script in place of the relinker put in a small program that registers two buffers with these builds' `libSceVideoOut` and flips them at a fixed rate. `title_run.py`, the driver and its recorder are the real ones. I ran the tool on both finished builds with `--builds`, four captures of 300 frames each:

| Program on `main` and on the change | Mean interval | Rows marked `separate` |
| --- | --- | --- |
| 20 ms and 20 ms, three comparisons | 20.00 and 20.00 ms each time | none |
| 20 ms and 22 ms | 20.00 and 22.00 ms, +10.0% | mean, p50 and p99 |

A run with `--trace-seconds 3:5` and two captures each gave the same +10.0%.

In another run with two captures each, the program aborted in one recorded start. The tool repeated that capture and named it in the report. The program also changed its save files; every capture still began with the original ones. Ctrl+C during a recorded start ended the title and the tool. All six reports pass the label check. The program does no GPU work, so the GPU row was 0 in all of them.

**Tests.** `performance_pair` in CTest runs 34 cases: all pass on Linux with Python 3.9 to 3.14. With Windows Python 3.12.10, MSYS2 Python 3.14.11 and Git 2.56.1 under Wine 9.0, 29 pass and 5 are skipped: they need a POSIX terminal or a Linux fixture. I left out the `git submodule update` call there, because Git's shell hangs in Wine; the fixtures have no submodules. Each of 27 edits that remove a check or change a rule makes at least one case fail. `title_run`, `performance_capture`, `performance_compare`, `performance_csv`, `pr_labels` and `check_conventions.py` pass.

After the real builds and captures I only changed text (the exit code of a crashed title, the wording of the chance, the help of the options) and how the report files are written, which failed on Python 3.9.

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
