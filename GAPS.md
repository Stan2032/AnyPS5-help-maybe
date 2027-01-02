# Gap lists

Started 1 Jan 2027 (Stan: "never say ready, work out the gaps via files and mental breakdowns and ever single possible variable to any given thing"). For each piece of work: every variable that could change the result, what was tested, and what would prove it wrong. A row is closed only by a run with a log. "Can't here" means this machine can't answer it. Nothing in this file is called finished.

## A. Bindless tests back on lavapipe (`fix/agc-tests-bindless-skip-lavapipe`, 0b918c88752 = the tested merge with main b8ea0822214; opened 1 Jan as #35094)
Would be wrong if: any of the 14 re-enabled tests crashes or fails on upstream's CI, or a re-enabled test passes without using the bindless path.

| Variable | Tested | Open |
|---|---|---|
| Main version | 64cfe5f7e26; merged with b8ea0822214 (after #28291's recorder rewrite, 1 Jan): 20 pass, 2 skip, none fail on all three Mesas | main moves daily: d14480c8535 merges cleanly, not run |
| Mesa version | 25.2.8, 26.0.8, 26.2.6 | later Mesa |
| LLVM under 26.2.6 | 20.1.2 (CI's) and 23, both on the exact files (1 Jan) | - |
| CPU features | `avx` cap on all three Mesas; native AVX-512 on 26.2.6; the tripwire with both | avx2 on 26.2.6 and native on all three Mesas are in too (1 Jan); a CPU without AVX |
| Crash hidden on this machine | tripwire renderer traps the faulting load with no active lane: 20 tests never trap, the skipped one does | other faulting operations with no active lane (texel fetch, store, atomic) are not trapped |
| SPIRV-Tools | on and off (1 Jan) | - |
| Repeats | 19 runs over all settings, each 20 pass and 2 skip (1 Jan) | rarer flakes than 1 in 19 |
| Load | -j1, -j2 under 30 s; -j4 up to 36.5 s | CI's load is unknown |
| The path is really used | control: every heap entry stored at slot 0 fails all 14 re-enabled tests and both new ones, by reading the wrong picture (1 Jan). Image mode forced to 0 fails only 9 of 20, because mode 0 is the normal mode for the rest | - |
| Other open PRs | #29679 merged privately with ours on main 84064b08c32 (local/bl-29679): 45 bindless tests on tripwire, 26.2.6, 25.2.8: 42 pass, 3 skip, 0 fail, 0 VUID. 306 open PRs found by search: #29101, #29121, #29123, #29679, #30801 conflict next to the removed skip, none removes it; #28866 in the test list | PRs the search did not return; the same for #29101, #29121, #29123, #30801 (not run: they conflict with main in many files) |
| With #28866 merged in | its bindless_pixel_lanes runs for the first time: 22 pass, 2 skip on 25.2.8, 26.2.6 and the tripwire (local/28866-plus-bl) | - |
| `lazy_alias` skip | fails on lavapipe for a reason of its own | whether it passes on any Linux GPU: can't here |
| Hardware GPU, Windows, macOS | - | can't here |

## B. #28866, lane tables (27b2255ab55; maintainers will merge main into it)
Would be wrong if: a lane outside the proven set reads a table entry it did not load, or the #28515 shader stops compiling on the new main.

| Variable | Tested | Open |
|---|---|---|
| Main version | its own base 3fd2b29a8c9; private merge with b8ea0822214 (one conflict, a test list): 173 tests, 147 pass and 26 skip on 26.2.6, 145 and 28 on 25.2.8, none fail (1 Jan) | the maintainers' own merge, once it exists |
| #21199 moved the load's EXEC operand from 4 to 5 | read our diff: it uses `read.written`, never an operand number | closed by the run on the merged tree (1 Jan) |
| A load through a TYPE 2 V# keeps the old register value | read: LaneRecords poisons the table when the type is not 0, so it faults instead of sampling the kept T# | no test has such a table; a title that relies on it would fault |
| Lanes per wave on the host | 4, 8, 16 and 32 on lavapipe (32 on a private build; on the merged tree 8 and 32, where `waterfall_images` skips at 8 and passes at 32); on an RX 6700 XT eudaryon selected 68 tests: none failed, 1 skipped, the same one as on main (31 Dec) | NVIDIA, Intel |
| Guest wave size | 32 and 64 | - |
| The real #28515 shader | compiled on older mains; the last run in the log is from 27 Dec | **the shader file went with the old container (31 Dec; whole disk searched 1 Jan)**, so the new main can't be checked against it. Needs the file again |
| The game itself (PPSA01859) | eudaryon got in-game frames with an early version of the branch (Dec, before #21199 and the other changes since) | the current version: can't here |

## C. PR 9, nested joins (Watch Dogs; dc0af8b20e7, waits for #28866)
Same rows as B. Private merge onto #28866 + main b8ea0822214 (no conflict): the same counts as B at 8 lanes, and at 32 lanes `waterfall_images`, which holds the nested-join case and the one that must be refused, passes (1 Jan). Open: its shader file was lost too, and the pushed branch does not contain #28866's current head.

At 32 lanes two tests go over their time limits on my 4 cores: `image_table` (30 s; main does it too, at 8 lanes) and `split_table_call_run` (200 s; gdb shows LLVM compiling the whole time, and #34605 made that test bigger on 31 Dec). Plain main 84064b08c32 takes 353 s on the second one at 32 lanes and passes (27 s at 8 lanes, 1 Jan; other builds were running), so the 200 s limit, not #28866, explains that timeout.

## D. #35010, table store channels (1e63fb390fe = 250ceb0a1fa + a docs-only correction, open upstream)
Would be wrong if: a store through a table writes other channels than a direct store of the same T#.

| Variable | Tested | Open |
|---|---|---|
| Formats, DST_SEL, DMASK, D16 | committed test: 26 formats, 2 masks. Private probe 1 Jan (data/tablesel/mask_probe_patch.py) on main 84064b08c32: all 15 masks, 26 formats, 14 channel orders (+1 per format), 32- and 16-bit data: 4 x 5940 comparisons with a direct store on 26.2.6 and 25.2.8, none differ. Without the shader fix 1883 of 5940 differ (32-bit data) and 0 of 5940 with 16-bit data: the fix leaves D16 stores alone, so the 16-bit half only shows that nothing broke | compares with a direct store, so an error shared by both would not show; the 1296 channel orders are not all run; W=1 on three-channel formats is refused by the recompiler |
| Bindless path | does not exist for stores: `BindlessCandidate` (ResourceMaterializer.cpp:3610) takes only sampled images. Seen in a run too: with every heap entry at slot 0 the 260 and 52 store comparisons still match. The 20 bindless tests pass with this PR merged in (1 Jan) | - |
| Hardware GPU | - | can't here |

## E. #33977, header check once (f879e021bba, open upstream)
Open: a title measurement (the label asks for it); its effect on shaders that never use the path is nil by construction, not measured on main b8ea0822214.

## F. #34931, capture tool (498dad30795, open upstream)
Open: a real game, a hardware GPU, Windows with a real console, macOS.

## G. #35212 (PR 5), one BDA store lookup (9c060de42b9, open upstream since 1 Jan 18:08 UTC)
Open: no title shader known that gains. Both real shaders I had showed no change, and both files are lost (see B).

## H. PR 12 and the rounding fix (wait for #35010; rounding is on the page as a draft since 2 Jan)
Rounding, open: no title and no hardware GPU; Windows and macOS not built; the reference is our own bound store, not a console. Settled 2 Jan: 12 formats, 3 Mesa versions, 8 and 32 lanes, 872 related tests, module size +4%.
Both together (local/combined31, older main) pass the same wide probe: 6 x 6180 comparisons on 3 renderers, none differ (1 Jan). Rehearsed: both merge without conflict onto main 84064b08c32 + #35010, and the corrected debt note survives.
Open: main after #35010; PR 12's gain on a real shader. The bindless path is not open: stores never take it (see D).

## I. Per-lane texture choice without a branch (local, on top of #34602; started 1 Jan)
Known before any claim:
1. No title is known to need the branch-free form. Ghost of Yotei has the form with a branch, which already works.
2. Depends on #34602, which is open. If it is closed or changed, redo the base.
Settled 1 Jan: a choice that can't be rebuilt makes the recompiler refuse, as main does (the other rule gave 36 wrong of 378; this one 0). Upstream's tests require it.
Needs #28866's prover, so a second step: an if/else choice whose registers held other data before (ifuu with junk), and a per-lane table read as a choice (vu, vv, ifvu).
To settle, each with a run:
- shaders main compiles must give the same SPIR-V (compare over the tests' shaders and the random sets);
- T# halves read from different lanes: right or refused, never wrong (pick2.py hzf, hzl, hzm);
- choice made under partial EXEC (undefined value in the other lanes);
- samplers chosen per lane, sampled reads, pixel shaders, 8-lane and 16-lane devices, wave64;
- a null T# as one choice; more than 64 choices; compile cost.
Not covered by design, for now: image stores and atomics, buffers (V#), a per-lane table read as one of the choices (vu, vv, ifvu).

## J. Lane masks that are nested, joined or 64 lanes wide (local/lanes-llvm, on top of #28866; updated 2027-01-01 22:08 UTC)
What it is: a general check for "every lane that reads also loaded", in place of #28866's AND-only one. Would replace PR 9's two special rules.
Would be wrong if: it says yes for a lane that reads without having loaded. That is silent (null texture, zeros). Everything below is aimed at that.
| Part | Evidence | What is missing |
|---|---|---|
| Logic | model test 13.8 million claims, 0 wrong; unit test; 21 breaks caught | a reader other than me |
| Whole shaders | 156 of 160 valid programs right (56 with #28866 alone); scrambled 4,100, 0 wrong | SDWA compares, 64-bit compares mixed with words, pixel shaders, 8 and 16 lanes |
| Waterfall tests | pass at 32 lanes on the #28866 tree with six new programs | a hardware run |
| Ordinary loop with a new T# per pass | main and #28866 fault or refuse, ours right | a game known to have it |
| Cost | 656 steps on generated shaders, 50 ms worst case | a big real shader |
| Helper lanes | none | on AMD Windows they are left out of host ballots (debt, shader.md); only derivatives could be affected |
| Shaders accepted before | not yet | same output before and after (fingerprints) |
| Registered unit test, debt text, conventions, overlap search | not yet | do before the page |
Refused or loud on purpose: a T# kept from an earlier pass, or picked from two table loads; buffers and stores; more than 128 nested conditions; arithmetic on masks.
Known game for the joined form only: Watch Dogs: Legion `e001c80100`.

## K. "Skipped": a job refused because of a load the shader skipped (local branch fix/shader-skipped-descriptor-load, afecfdcf1c0 on main 9e9091600fc; written 2027-01-02 10:30 UTC)
- **Known:** cause seen in the IR (a copied image access picked by a structurizer flag). Two permanent tests, both fail on main. Tape evaluator hands any unreadable load to this one, so there is one place to change; APS5_VERIFY_SRT_COMPACT run passes; 66 plan-test modes: same set of non-zero exits as main (they need their own settings).
- **Checked on paper:** slot sharing. All uses of a load are rewritten to read its slot, so a fault always carries the slot's first load, the one the fix compares. A descriptor whose pointer comes through another bad pointer carries the inner load, which has its own slot.
- **Why a skipped slot is proof:** a slot is skipped only when no block that loads it was visited, and visiting stops only at branches evaluated from clean memory. A load dominates its uses, so a copy that names it cannot run.
- **Gaps:** no title known; software renderer only; no game-sized shader seen in the band; cost is a scan of the slots per zeroed descriptor, only after a fault.
- **What would prove it wrong:** a generated run where a null pointer is used and neither a fault nor "nothing stored" follows, or a wrong value.

## L. "Pointers": a shader stopped because of a texture it never uses (local branch fix/shader-split-descriptor-guards, uncommitted on main d851e6531fd)
- **Known:** full graphics run without failures; random runs with good pointers all right, seeds 1-3 and 11-13; null used is always stopped or stores nothing. Buffers chosen by path are right on main and unchanged by the fix (rawbuf.py, four sizes).
- **Checked on paper 2027-01-02 10:30:** two reads count as equal although only one carries the check. EquivalentValue is used only inside the tracker and the plan builder, no later pass merges reads, and a flagged copy always has its original load kept and checked. The one plan-test shader that changes (2,731 to 2,738 words) differs only in where the check stands: moved from the image read to the load, plus one phi.
- **Gaps:** per-lane picks, empty EXEC and pixel stage only by hand; Mesa 26.0.8, 25.2.8 and 32 lanes only for the new test; not yet on today's main; not yet with the value-dominance fix (34602).

## M. "Registers" (page: Branches): a T# or S# that two branches load at a register offset (fix/shader-web-check-live-words ce4d8a15fc4 on main 4e4f7ecbfc1; written 2027-01-02)
Would be wrong if: a run that is right on main changes, or any run samples a texture its lanes did not load.
| Part | Evidence | What is missing |
|---|---|---|
| Right or refused, never wrong | 1,164 runs with complete descriptors: 662 right, 254 fault (Pointers bug, all right with both fixes), 248 refused, 0 wrong; main 295 right, 2 wrong | only T# and S# of sampled reads; image stores and buffers checked by hand |
| Both halves of the fix are needed | each removed once: the test fails | - |
| Existing shaders | 487 of 487 programs identical | a big real shader |
| Limit of 64 | 9 of 230 long shaders now stop there after main's pipeline error | Evergate's fix lifts it; not run together |
| Offsets | user-data registers only. An offset the shader loads itself faults when the path is taken, on main too (offs.py) | - |
| Renderers | own test on 26.2.6, 26.0.8, 25.2.8 at 8 lanes and at 32 lanes | hardware, a title |

## N. "Evergate": more than 64 descriptors (fix/shader-descriptor-web-limit a3b275f680b on Pointers)
Would be wrong if: past the limit a lane gets a texture made from two reads.
Known: 300 programs, 178 refused before and 3 now, none newly refused, 0 wrong; 494 of 494 programs identical. Each mixed run that gave a value uses only a read main accepts by itself (mixsplit.py).
Missing: how many pairs Evergate's own shader has (limit 64 pairs); a full run (each safeguard was removed once, LOG 2 Jan 17:19); a title.

## O. "Computed": a T# read from a buffer at an offset computed in the shader, on one path (fix/shader-computed-descriptor-offset on Pointers, not squashed)
Would be wrong if: bad data in a list on a skipped path stops the shader, or two halves from two reads count as one T#.
Known: every safeguard removal is caught; pairs against Pointers lose nothing but the unmapped case (a list behind an unmapped pointer faults at the load); 494 of 494 programs identical.
Missing: a full run, a title, S# (still faults: all 116 leftovers).

## P. What my testers can't see
- Halves of two T#s: every test record has the same size and format, so a T# made from two records samples like the first one. A check that such a mixture is *refused* needs the plan, not the picture.
- webfuzz with RAW=1 was wrong until 2027-01-02 16:30 (offset registers reused). Every number before that is void.
- The driver prints a fault only about three times per process, so "fault" and "nothing stored" are one category.

## Q. Table offsets (Sums)
- No report has this exact chain, so how common it is in games is unknown. s_add_u32 is the ordinary scalar add, which makes it likely, not proven.
- Unknown: why it was never reported. Perhaps compilers fold the addend into the load's own offset field, so the add disappears.
- Stride found as a common divisor can be smaller than the record; then the table holds more entries than the game has. Cost not measured yet.
