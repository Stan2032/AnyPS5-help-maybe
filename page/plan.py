"""The plan: everything worth doing, doing now, held, or dropped. One place, so nothing gets lost.

This file is the original. page/build_history.py turns it into the Plan view of the page and into PLAN.md.
It is a record of ideas, not a promise and not an order: before starting any item, check live that it is still
open, that nobody else has it, and that its facts still hold.

Each item: key, stage, word, title, why, next step, needs, wrong (what would rule it out), links, checked (date).
Stages: now, next, held, idea, dropped.
"""
STAGES = [('now', 'Now', 'Being worked on'),
          ('next', 'Next', 'In this order, more or less'),
          ('held', 'Held', 'Waiting for someone or something'),
          ('idea', 'Ideas', 'Not started, and may come to nothing'),
          ('dropped', 'Dropped', 'Tried or checked, and why not')]
P = {}
def p(key, stage, word, title, why, step, needs='', wrong='', links=(), checked='2 Jan'):
    assert key not in P and stage in {s[0] for s in STAGES}
    P[key] = dict(stage=stage, word=word, title=title, why=why, step=step, needs=needs, wrong=wrong, links=links, checked=checked)

p('pointers', 'held', 'Pointers', 'A shader no longer stops because of a texture it never uses',
  'Main stops a whole shader when a texture address on a path it did not take is empty. Random tests found it. No game is known to hit it.',
  'Open since 2 Jan. I answer anything the review finds.', needs='A review.', links=(35549,),
  wrong='A bad address the shader really uses goes unreported.')
p('skipped', 'held', 'Skipped', 'A job is no longer refused because of a load that was skipped',
  'A second bug in main, next to Pointers: the whole job is refused before it runs. It happens in programs of a certain size, when the compiler copies the texture read onto each path. Found by the same random tests. No game is known to hit it.',
  'Open since 2 Jan. I answer anything the review finds.', needs='A review.', links=(35408,),
  wrong='The job runs, but reads a texture that should have been loaded.')
p('branches', 'held', 'Branches', 'A sampler or texture loaded on two branches is the right one on both',
  'A third bug in main, and the only one that gives a wrong picture without any error. If two branches load the same sampler and only the second one runs, the shader uses a blank sampler. The same thing with a texture stops the job from being built. Found while testing Computed. No game is known to hit it.',
  'Open since 2 Jan. I answer anything the review finds.', needs='A review.', links=(35550,),
  wrong='It keeps apart paths that should be one, so a big shader passes the limit on textures.')
p('evergate', 'now', 'Evergate', 'Shaders that choose between very many textures compile',
  'The game Evergate stops at a fixed limit in the shader code. Nobody has a pull request for it.',
  'Of 300 random shaders, main refuses 178 and the fix 3, and none read a wrong texture. Each safety check was removed once, which showed three missing tests, now added. A full run of every graphics test is next. It opens as a draft on top of Pointers.',
  needs='Someone with a capture of the game to replay it. JJenkx and ciurlaro have one.',
  wrong='The real shader needs more than 64 textures at one place, or has another shape.')
p('computed', 'now', 'Computed', 'A branch can pick its texture from a list by a number worked out while running',
  'Main treats such a path as never taken, so the shader stops if it is. Evergate uses reads of this kind. My first version would have broken shaders that work today, which an existing test caught.',
  'Of 260 random shaders none lost a right result, and 72 more runs come out right. Samplers picked this way still stop. A full run of every graphics test is next. It goes on top of Pointers.',
  wrong='It stops a shader that works today because unused data in the list is bad.')
p('sums', 'now', 'Sums', 'A shader may step through a texture list with an ordinary add',
  "Main refuses a shader as soon as the position in its texture list goes through the PS5's ordinary add instruction, and it refuses loops that step through the list. Subtracting from the position can stop the shader while it runs.",
  'The third version makes 45 of 92 small hand-written shaders right that main refuses or stops, and loses none. Random shaders and a full run of every graphics test are next. It does not wait for another fix.',
  wrong='A random shader that is right on main and not with the fix, or a shader that works today coming out different.')
p('spans', 'next', 'Spans', "Check Remi-Bon's faster memory reads next to our faster writes",
  'Their #35256 is the reading half of what Writes does. The two should work together.',
  'Run the memory tests with both. Comment only if it finds a fault.', links=(35212,))
p('coverage', 'next', 'Coverage', 'Map which shader instructions no test reaches',
  'It shows where hidden bugs are most likely, instead of guessing.',
  'List every instruction the code handles, and count how often the tests run each one.',
  wrong='The map only repeats what the test names already say.')
p('formats', 'next', 'Formats', 'Random tests for typed memory reads and writes',
  'Random tests have found several real bugs. This part has had none.',
  'Write the generator and compare two renderer versions.')
p('rare', 'next', 'Rare', 'Random tests for the rarer instructions',
  'Small-field maths, 64-bit numbers, scratch memory and append counters are barely tested.',
  'Start with whatever Coverage shows as never run.')

p('masks', 'held', 'Masks', 'One proof for which lanes loaded a texture, in place of several special rules',
  'It accepts many more loops than Lanes does, including the shape seen in Watch Dogs. 24,000 random programs gave no wrong answer.',
  'After Lanes merges: move it over, test again, then a ticket.', needs='Lanes (#28866) to merge.',
  wrong='It says yes for a lane that never loaded its texture. That would be silent, so most tests aim at it.', links=(28866, 21176))
p('watchdogs', 'held', 'Watch Dogs', 'The shader that stops Watch Dogs: Legion',
  'A small fix is written. Masks would cover it too, so only one of the two will go up.',
  'Decide between them once Lanes has merged.', needs='Lanes (#28866) to merge, and the shader file again if it still exists.', links=(28866, 21176))
p('choice', 'held', 'Choice', 'Each lane picks its own texture without a branch',
  'Main refuses these shaders. No game is known to need it.',
  'Open as a draft since 2 Jan. When #34602 merges: I update it and test again, then you press Ready for review.', needs="oneandonlydean's #34602 to merge.", links=(35407,),
  wrong='It picks a texture made of two halves from different lanes.')
p('rounding', 'held', 'Rounding', 'Writes through an image table round colours the same way direct writes do',
  'Without it, some colours are stored one step too low. No game is known to show it.',
  'Open as a draft since 2 Jan. When Channels merges: I update it and test again, then you press Ready for review.', needs='Channels (#35010) to merge.',
  wrong='A real graphics card already rounds these the right way, so nothing changes there.', links=(35376, 35010))
p('stores', 'held', 'Stores', 'Image writes through a table compile to less code',
  'Much smaller on shaders I made up. It changed nothing in the two game shaders I had.',
  'After Channels merges: check again that it is worth having.', needs='Channels (#35010) to merge.',
  wrong='No real shader gains from it.', links=(35010,))
p('re4', 'held', 'Resident Evil', 'Resident Evil 4 and 2: shader errors',
  'Lanes may already fix it. Nobody has tried it yet.',
  'Read the result when someone posts it.', needs='Someone with the game.', links=(7345, 28866))

p('samplers', 'idea', 'Samplers', 'Bad sampler settings on an unused path no longer refuse a shader',
  'Main forgives a bad texture on a path that is not taken, but not a bad sampler. Seen while testing Computed.',
  'Find out whether the same check can be made for samplers while the shader runs.')
p('trend', 'idea', 'Trend', 'Measure compile cost on the same shaders every week',
  '#32760 made a big shader 7% more work to compile in December. A weekly number would show that at once.',
  'Pick about ten fixed shaders and record the numbers per main version.', wrong='The numbers jump around more than real changes do.', links=(33977,))
p('daily', 'idea', 'Daily', 'Run every graphics test on the newest main once a day',
  'A break is easiest to fix on the day it lands.',
  'Reuse the full-run script and report only new failures.', needs="It uses a good part of an hour of this machine's time.")
p('survey', 'idea', 'Survey', 'Count open game reports by cause again',
  'The biggest cause is the best next target. The last count is from early December.',
  'Sort the open reports by error message and pick the largest group nobody works on.')
p('samples', 'idea', 'Samples', 'Turn each shader failure report into a small made-up test',
  'Real shader files get lost: two of ours went with the old machine. A small test stays in the project.',
  'Start with the next report that shows enough of the shader.')
p('pixels', 'idea', 'Pixels', 'Repeat the random tests in pixel shaders',
  'Nearly all of them run as compute shaders, but games mostly draw.',
  'Reuse the generators with a drawing harness.')
p('buffers', 'idea', 'Buffers', 'The same care for buffers as for textures',
  'Pointers, Choice and Masks only cover textures. Buffers still go through one guess that is checked at run time.',
  'First find a report that needs it. None is known today: the one in The Last of Us Part I was fixed by #34569.')
p('halves', 'idea', 'Halves', '16-bit reads through a table round the wrong way for huge values',
  'Values above 65,519 become infinity instead of 65,504. It is a documented limit in main.',
  'After Channels merges, check first that a game does this.', needs='Channels (#35010) to merge.', wrong='No game stores such values.', links=(35010,))
p('hardware', 'idea', 'Hardware', 'Run the tests on a real graphics card',
  'Everything here runs on a software renderer. So far other people test on real cards for us.',
  'Either your GTX 1050 PC or a rented card.', needs='Your PC linked, or your OK to spend about $1.')
p('links', 'idea', 'Links', 'Make the connections map better at spotting surprises',
  'It ranks which new changes could affect our work. It has only been checked on two past cases.',
  'Try it on ten more old cases before trusting it.', wrong='Reading the changed files by hand finds the same things.')

p('inline', 'dropped', 'Inline', 'Merge helper functions before the driver sees them',
  'Writes does better without needing a setting, and this made compiling 30 to 43 times slower on your NVIDIA card.',
  'Only if someone asks for it. The branch is kept.', links=(13538, 35212), checked='31 Dec')
p('registers', 'dropped', 'Registers', 'Missing point-size settings when a draw is reused',
  'Nawid3333 fixed the same thing in #32765.', 'Nothing.', checked='27 Dec')
p('recipe', 'dropped', 'Recipe', 'The draw recipe test that failed on busy machines',
  "brajankw's #29050 fixed it on main on 6 December.", 'Nothing. There is no need to reopen #28235.', links=(28235,))
p('upper', 'dropped', 'Upper', 'Keep the upper half of a register after a small image read',
  'Nawid3333 offered to write it and was invited to.', 'Nothing, unless they ask for a test.', checked='1 Jan')

HELP = [('Shader files', 'The two game shaders, if you still have them: shader_217207ec00 and e001c80100.'),
        ('Your PC', 'The GTX 1050, linked through Remote Control, for tests on a real card.'),
        ('A rented card', 'Your OK to spend about $1, with credit on Hugging Face.'),
        ('A player', 'Someone with a PS5 game who can record before-and-after numbers for Headers and Writes.')]
