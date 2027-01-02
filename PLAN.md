# Plan

Made from `page/plan.py` by `page/build_history.py`; edit that file, not this one. Ideas, not promises: check each item live before starting it.

## Now
Being worked on.

- **Evergate** (checked 2 Jan): Shaders that choose between very many textures compile. The game Evergate stops at a fixed limit in the shader code. Nobody has a pull request for it. *Next step:* Of 300 random shaders, main refuses 178 and the fix 3, and none read a wrong texture. Each safety check was removed once, which showed three missing tests, now added. A full run of every graphics test is next. It opens as a draft on top of Pointers. *Needs:* Someone with a capture of the game to replay it. JJenkx and ciurlaro have one. *Wrong if:* The real shader needs more than 64 textures at one place, or has another shape.
- **Computed** (checked 2 Jan): A branch can pick its texture from a list by a number worked out while running. Main treats such a path as never taken, so the shader stops if it is. Evergate uses reads of this kind. My first version would have broken shaders that work today, which an existing test caught. *Next step:* Of 260 random shaders none lost a right result, and 72 more runs come out right. Samplers picked this way still stop. A full run of every graphics test is next. It goes on top of Pointers. *Wrong if:* It stops a shader that works today because unused data in the list is bad.
- **Sums** (checked 2 Jan): A shader may step through a texture list with an ordinary add. Main refuses a shader as soon as the position in its texture list goes through the PS5's ordinary add instruction, and it refuses loops that step through the list. Subtracting from the position can stop the shader while it runs. *Next step:* The third version makes 45 of 92 small hand-written shaders right that main refuses or stops, and loses none. Random shaders and a full run of every graphics test are next. It does not wait for another fix. *Wrong if:* A random shader that is right on main and not with the fix, or a shader that works today coming out different.

## Next
In this order, more or less.

- **Spans** (checked 2 Jan): Check Remi-Bon's faster memory reads next to our faster writes. Their #35256 is the reading half of what Writes does. The two should work together. *Next step:* Run the memory tests with both. Comment only if it finds a fault. *Threads:* #35212
- **Coverage** (checked 2 Jan): Map which shader instructions no test reaches. It shows where hidden bugs are most likely, instead of guessing. *Next step:* List every instruction the code handles, and count how often the tests run each one. *Wrong if:* The map only repeats what the test names already say.
- **Formats** (checked 2 Jan): Random tests for typed memory reads and writes. Random tests have found several real bugs. This part has had none. *Next step:* Write the generator and compare two renderer versions.
- **Rare** (checked 2 Jan): Random tests for the rarer instructions. Small-field maths, 64-bit numbers, scratch memory and append counters are barely tested. *Next step:* Start with whatever Coverage shows as never run.

## Held
Waiting for someone or something.

- **Pointers** (checked 2 Jan): A shader no longer stops because of a texture it never uses. Main stops a whole shader when a texture address on a path it did not take is empty. Random tests found it. No game is known to hit it. *Next step:* Open since 2 Jan. I answer anything the review finds. *Needs:* A review. *Wrong if:* A bad address the shader really uses goes unreported. *Threads:* #35549
- **Skipped** (checked 2 Jan): A job is no longer refused because of a load that was skipped. A second bug in main, next to Pointers: the whole job is refused before it runs. It happens in programs of a certain size, when the compiler copies the texture read onto each path. Found by the same random tests. No game is known to hit it. *Next step:* Open since 2 Jan. I answer anything the review finds. *Needs:* A review. *Wrong if:* The job runs, but reads a texture that should have been loaded. *Threads:* #35408
- **Branches** (checked 2 Jan): A sampler or texture loaded on two branches is the right one on both. A third bug in main, and the only one that gives a wrong picture without any error. If two branches load the same sampler and only the second one runs, the shader uses a blank sampler. The same thing with a texture stops the job from being built. Found while testing Computed. No game is known to hit it. *Next step:* Open since 2 Jan. I answer anything the review finds. *Needs:* A review. *Wrong if:* It keeps apart paths that should be one, so a big shader passes the limit on textures. *Threads:* #35550
- **Masks** (checked 2 Jan): One proof for which lanes loaded a texture, in place of several special rules. It accepts many more loops than Lanes does, including the shape seen in Watch Dogs. 24,000 random programs gave no wrong answer. *Next step:* After Lanes merges: move it over, test again, then a ticket. *Needs:* Lanes (#28866) to merge. *Wrong if:* It says yes for a lane that never loaded its texture. That would be silent, so most tests aim at it. *Threads:* #28866, #21176
- **Watch Dogs** (checked 2 Jan): The shader that stops Watch Dogs: Legion. A small fix is written. Masks would cover it too, so only one of the two will go up. *Next step:* Decide between them once Lanes has merged. *Needs:* Lanes (#28866) to merge, and the shader file again if it still exists. *Threads:* #28866, #21176
- **Choice** (checked 2 Jan): Each lane picks its own texture without a branch. Main refuses these shaders. No game is known to need it. *Next step:* Open as a draft since 2 Jan. When #34602 merges: I update it and test again, then you press Ready for review. *Needs:* oneandonlydean's #34602 to merge. *Wrong if:* It picks a texture made of two halves from different lanes. *Threads:* #35407
- **Rounding** (checked 2 Jan): Writes through an image table round colours the same way direct writes do. Without it, some colours are stored one step too low. No game is known to show it. *Next step:* Open as a draft since 2 Jan. When Channels merges: I update it and test again, then you press Ready for review. *Needs:* Channels (#35010) to merge. *Wrong if:* A real graphics card already rounds these the right way, so nothing changes there. *Threads:* #35376, #35010
- **Stores** (checked 2 Jan): Image writes through a table compile to less code. Much smaller on shaders I made up. It changed nothing in the two game shaders I had. *Next step:* After Channels merges: check again that it is worth having. *Needs:* Channels (#35010) to merge. *Wrong if:* No real shader gains from it. *Threads:* #35010
- **Resident Evil** (checked 2 Jan): Resident Evil 4 and 2: shader errors. Lanes may already fix it. Nobody has tried it yet. *Next step:* Read the result when someone posts it. *Needs:* Someone with the game. *Threads:* #7345, #28866

## Ideas
Not started, and may come to nothing.

- **Samplers** (checked 2 Jan): Bad sampler settings on an unused path no longer refuse a shader. Main forgives a bad texture on a path that is not taken, but not a bad sampler. Seen while testing Computed. *Next step:* Find out whether the same check can be made for samplers while the shader runs.
- **Trend** (checked 2 Jan): Measure compile cost on the same shaders every week. #32760 made a big shader 7% more work to compile in December. A weekly number would show that at once. *Next step:* Pick about ten fixed shaders and record the numbers per main version. *Wrong if:* The numbers jump around more than real changes do. *Threads:* #33977
- **Daily** (checked 2 Jan): Run every graphics test on the newest main once a day. A break is easiest to fix on the day it lands. *Next step:* Reuse the full-run script and report only new failures. *Needs:* It uses a good part of an hour of this machine's time.
- **Survey** (checked 2 Jan): Count open game reports by cause again. The biggest cause is the best next target. The last count is from early December. *Next step:* Sort the open reports by error message and pick the largest group nobody works on.
- **Samples** (checked 2 Jan): Turn each shader failure report into a small made-up test. Real shader files get lost: two of ours went with the old machine. A small test stays in the project. *Next step:* Start with the next report that shows enough of the shader.
- **Pixels** (checked 2 Jan): Repeat the random tests in pixel shaders. Nearly all of them run as compute shaders, but games mostly draw. *Next step:* Reuse the generators with a drawing harness.
- **Buffers** (checked 2 Jan): The same care for buffers as for textures. Pointers, Choice and Masks only cover textures. Buffers still go through one guess that is checked at run time. *Next step:* First find a report that needs it. None is known today: the one in The Last of Us Part I was fixed by #34569.
- **Halves** (checked 2 Jan): 16-bit reads through a table round the wrong way for huge values. Values above 65,519 become infinity instead of 65,504. It is a documented limit in main. *Next step:* After Channels merges, check first that a game does this. *Needs:* Channels (#35010) to merge. *Wrong if:* No game stores such values. *Threads:* #35010
- **Hardware** (checked 2 Jan): Run the tests on a real graphics card. Everything here runs on a software renderer. So far other people test on real cards for us. *Next step:* Either your GTX 1050 PC or a rented card. *Needs:* Your PC linked, or your OK to spend about $1.
- **Links** (checked 2 Jan): Make the connections map better at spotting surprises. It ranks which new changes could affect our work. It has only been checked on two past cases. *Next step:* Try it on ten more old cases before trusting it. *Wrong if:* Reading the changed files by hand finds the same things.

## Dropped
Tried or checked, and why not.

- **Inline** (checked 31 Dec): Merge helper functions before the driver sees them. Writes does better without needing a setting, and this made compiling 30 to 43 times slower on your NVIDIA card. *Next step:* Only if someone asks for it. The branch is kept. *Threads:* #13538, #35212
- **Registers** (checked 27 Dec): Missing point-size settings when a draw is reused. Nawid3333 fixed the same thing in #32765. *Next step:* Nothing.
- **Recipe** (checked 2 Jan): The draw recipe test that failed on busy machines. brajankw's #29050 fixed it on main on 6 December. *Next step:* Nothing. There is no need to reopen #28235. *Threads:* #28235
- **Upper** (checked 1 Jan): Keep the upper half of a register after a small image read. Nawid3333 offered to write it and was invited to. *Next step:* Nothing, unless they ask for a test.

## Help

- **Shader files:** The two game shaders, if you still have them: shader_217207ec00 and e001c80100.
- **Your PC:** The GTX 1050, linked through Remote Control, for tests on a real card.
- **A rented card:** Your OK to spend about $1, with credit on Hugging Face.
- **A player:** Someone with a PS5 game who can record before-and-after numbers for Headers and Writes.
