# A false fault on a path the shader never took (found 1 Jan 2027, 23:20 UTC, while testing the web limit)

**What happens on main.** A shader picks its T# or S# with an if: one path loads it through a pointer that is null
(or unmapped) in frames where that path isn't taken. The program never runs that load. On main the image read
reports `BDA access failed: address=0x0 instruction=<the load> bytes=4 stage=4 reason=1`.
- Compute: the invocation stops, its stores are lost.
- Pixel: run, not guessed (2 Jan): the whole draw's output is lost, 0 of 1,024 pixels right. (An earlier version of
  this file said "only a false report"; that was from reading and it was wrong.)

**Why.** Every word loaded through a pointer that itself came from memory is a "guarded slot": the driver reads it
when the work is recorded, marks it if it can't, and the shader checks the mark where it uses the word. When a T#
is chosen by control flow, the tracker replaces the one image read by one read per candidate and rebuilds each
candidate's words **at the image read**. Those copies carry the check with them, so all candidates are checked,
taken or not. For every other value the check sits at the program's own load. debt/shader.md:138 states the rule
that main breaks here ("raises a BDA fault only if the program executes it").

**Fix (third version, 2 Jan 00:15).** For a word whose loads all sit on paths (none of them runs before the image
read on every path): keep each of those loads alive in its own block (a `ReferenceU32`), so its check runs where the
program runs the load, and mark the copies `checkedAtLoad`. Everything else stays as on main.
- `KeepPathLoads` walks the descriptor words through joins, selects (and their conditions), readfirstlane and uniform
  operations.
- The rule is per word of memory ("slot"), not per load, and is worked out anew for each image read.

**What the first two versions got wrong, and what found it:**
1. v1 kept every load, also one that runs before the branches. Then "load a default T#, skip the read" with a null
   default was newly reported. Found by running each case in its own process (the driver prints one message only
   about 3 times, which had hidden the difference). Main is silent there, so v1 was stricter than main for no gain.
2. v2 decided per load. If the same record is loaded before the branches and again inside one, the two loads are one
   candidate; the copy of the inner one was marked as checked although only the outer load had run, so a null pointer
   on a path that IS taken was missed. Found by the random test (1 of 15,700 runs, seed 1 program 274).

**What changes for a program with a bad pointer on the path it does take:** still reported, at the load instead of
at the image read. New: also reported when a path's load runs but the image read is then never reached, as main does
for a T# with one source (checked: main reports that one at its load).

**Random test** (`ptrfuzz.py`, `FuzzPointers.cpp`): random ifs, loops, early exits, s_cselect, T# halves from two
pointers, samplers; the other pointers null. Judged by what is stored. 1,200 programs, seeds 1-3:
| runs | main 36331906888 | fix |
|---|---|---|
| every load that runs has a good pointer (8,732) | 2,975 stop wrongly, 5,613 right, 144 refused | 0 stop, 8,588 right, 144 refused |
| the texture or sampler used came through a null pointer | all stop, 90 refused | all stop, 90 refused |
| a null load ran but its value wasn't used | 1,152 right, 997 stop | 1,365 right, 784 stop |

**Refusals in that test, the same on main and with the fix:** s_cselect under a lane mask (known limit); "value IR Phi
incoming definition does not dominate its edge" (#34602 fixes that order, open); "descriptor source N reads
inaccessible ..., which no flat SRT slot records" (2 programs of 1,200: see below).

**Second, separate gap in main (not fixed here):** the recompiler's own block copying leaves a T#/S# join with an
"undefined" arm. The word then counts as having one source although its load sits on a path. If that path isn't
visited and its pointer is null, recording throws "descriptor source N reads inaccessible 0x0 at pc P, which no flat
SRT slot records" and the whole dispatch is refused. Sound fix by reading: accept the zeroed source when its slot is
held only by blocks that were proven not visited. Programs: seed 2, 207 and 330 (`mkone.py`, `dump.sh`).

**What would prove the fix wrong:** a case where the chosen candidate's word is marked and nothing is reported; a shader
without guarded words whose code changes; a game that logs new faults.

**Not handled, on purpose:** the driver still evaluates the unread candidate when it records the work and counts the
mark, so such a dispatch isn't cached (as today).

Duplicate search 1 Jan 23:28: issues and PRs for "BDA access failed" (11 + 66), "guarded SRT", "descriptor web"
fault, "descriptorWebArm", "unselected descriptor fault": nobody reports or fixes this. Comments on those threads were
only matched by the search, not read. 2 Jan 00:20: nobody has the "no flat SRT slot records" message in an issue title
or text either (the search returns loosely related threads; read by title only).
