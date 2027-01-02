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

p('pointers', 'now', 'Pointers', 'A shader no longer stops because of a texture it never uses',
  'Main stops a whole shader when a texture address on a path it did not take is empty. Random tests found it. No game is known to hit it.',
  'The random tests and a full graphics run held up on an older main. It is being built on today\'s main now. Next: repeat the checks there, then a ticket.',
  wrong='A bad address the shader really uses goes unreported.')
p('skipped', 'now', 'Skipped', 'A job is no longer refused because of a load that was skipped',
  'A second bug in main, next to Pointers: the whole job is refused before it runs. It happens in programs of a certain size, when the compiler copies the texture read onto each path. Found by the same random tests. No game is known to hit it.',
  'Both permanent tests and the random tests hold up. The full graphics run is going now. Next: other renderer versions, then a ticket.',
  wrong='The job runs, but reads a texture that should have been loaded.')
p('evergate', 'next', 'Evergate', 'Shaders that choose between very many textures compile',
  'The game Evergate stops at a fixed limit in the shader code. Nobody has a pull request for it.',
  'Find out why one of my own checks fails, then test on all renderer versions. It goes on top of Pointers.',
  needs='Someone with a capture of the game to replay it. JJenkx and ciurlaro have one.',
  wrong='It makes ordinary shaders slower to compile, or the real shader has another shape.')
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
p('choice', 'next', 'Choice', 'Each lane picks its own texture without a branch',
  'Main refuses these shaders. No game is known to need it.',
  'Test again on top of #34602 and on the newest main. Then it can go up as a draft, like Rounding.', needs="oneandonlydean's #34602 to merge before this one can.",
  wrong='It picks a texture made of two halves from different lanes.')
p('rounding', 'now', 'Rounding', 'Writes through an image table round colours the same way direct writes do',
  'Without it, some colours are stored one step too low. No game is known to show it.',
  'Checked on 2 Jan and on the Board to open as a draft. When Channels merges: update it, test again, then press Ready for review.', needs='You to open the draft. Then Channels (#35010) to merge.',
  wrong='A real graphics card already rounds these the right way, so nothing changes there.', links=(35010,))
p('stores', 'held', 'Stores', 'Image writes through a table compile to less code',
  'Much smaller on shaders I made up. It changed nothing in the two game shaders I had.',
  'After Channels merges: check again that it is worth having.', needs='Channels (#35010) to merge.',
  wrong='No real shader gains from it.', links=(35010,))
p('re4', 'held', 'Resident Evil', 'Resident Evil 4 and 2: shader errors',
  'Lanes may already fix it. Nobody has tried it yet.',
  'Read the result when someone posts it.', needs='Someone with the game.', links=(7345, 28866))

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
