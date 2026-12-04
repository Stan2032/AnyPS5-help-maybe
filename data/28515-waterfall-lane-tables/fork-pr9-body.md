Follow-up to the 28515 branch (topic/shader-lane-table-observed-loads, upstream PR 28866): two commits that get Watch Dogs: Legion's compute shader e001c80100 (discussion 21176) through its last waterfall, at pc 0x7a08.

### What
- `fix(shader)`: that waterfall runs in the else lanes of an if/else whose then branch holds its own waterfalls. Its load predicate and observed lanes are `(first ? laneBit(M0) : laneBit(M1)) && !done`, with the loop over `M1 & ~(doneMask & Ballot(true))`. The prover now handles a SelectU1 consequence (both arms), a LogicalNot consequence (through a BitwiseNot32 lane mask), and "done implies the lane is in doneMask" (the two join phis paired edge by edge; a word covered by its BitwiseAnd32 operands and by word 0 of a ballot). The one assumption, that a running lane's bit is in `Ballot(true)`, is the one `EntryLaneWalk::holdsOwnBit` already makes; `Ballot(c)` covers a lane only for a `c` in the ballot's block. Wave32 only.
- `test(shader)`: `NestedJoinWave32` (if/else with two waterfalls and a nested if/else in the then branch, T# loaded in the else lanes) and `NestedJoinStaleWave32` (the final waterfall over all saved lanes after only the else lanes loaded; must stay refused).

### Tested (lavapipe, LLVM 20.1.2, Mesa 25.2.8; main 63b98e5bf85 + 21776 a18f8b8 + these commits)
- `agc_shader_replay --prepare` of e001c80100: prepares, 3,874,847 SPIR-V words (without the commits: `GetImageResource dword 0` at the last waterfall). 28515's 217207ec00: unchanged, 1,834,616 words.
- WaterfallImages analysis: `NestedJoinWave32` refused with the 28515 commits alone and with them plus the word rule, accepted with these commits; `NestedJoinStaleWave32` refused in all three; every other case keeps its outcome.
- Mutation: each remaining rule piece, removed alone, makes `NestedJoinWave32` refused and e001c80100 fail; three pieces no test needed were removed.
- `agc_driver_waterfall_images` with the subgroup gate lowered: passes at 8 and 16 lanes, validation layer 1.4.363.1, no `VUID-`; fails without the commits.
- `agc_shader_disk_cache*`, `agc_shader_memory*`: pass.
- Full `^agc_` on lavapipe 25.2.8 (2,403 tests): 14 failures, all also failing on main 63b98e5bf85 (the 7 known lavapipe failures, and 5 address_draw_space_reuse cases that fail on lavapipe on main, fixed by upstream PR 28863), plus two that only needed missing build targets and pass once built. 139 skips are lavapipe capability skips.
- Not run on a GPU or on the title.
