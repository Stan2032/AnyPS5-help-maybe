# Descriptor webs past the path limit: pick by value, not by path

Started 2027-01-01 23:15 UTC. Issue 7459 (still open): Evergate (PPSA01886) is refused 18 s in, "more than 512 descriptor states". Nobody has a PR.

## What is known (from the thread, not checked by me: the capture is an attachment I can't fetch)
- Fragment shader, wave64, 2,080 words, 29 texture reads. One web: 512+ states, 0 lane selections, 39 arms at the limit; 594 states and 56 arms, or 621 states and more than 64 arms, with the limit raised.
- Distinct values per dword of the T#: 20 in dwords 0-1, 18 and 16 in dwords 2-3, only 7-8 in dwords 4-7.
- JJenkx: bound the count, don't move the limit; suggests the direction of 22767.

## Reading of those numbers (a guess until someone replays the capture)
At most 8 whole T#s reach the read. The rest are mixtures: the low four registers were reused for other values (an S# or V# is 4 dwords) on some paths. The search multiplies these per path.

## Idea (second version, 23:25 UTC)
When the path search overflows, collect the whole descriptors whose every dword reaches the read (same pointer, consecutive words). Give every dword a number beside it, through the same joins: which whole descriptor its value was loaded from, or "none". At the read: all numbers equal and not "none" -> that descriptor's own read. Otherwise InvalidDescriptor fault.
Size grows with the sum of the joins per dword, not with their product.

### First version, dropped
Compared the live words with each candidate's captured words at the read. Two faults:
- every captured word is read behind an "unreadable, stop" check, so a path the game never takes could stop the shader;
- 8 words x 8 candidates gave about 130 early returns, and lavapipe silently runs nothing past some nesting depth (108 fine, 128 not; same on Mesa 25.2.8 and 26.2.6, 4/8/32 lanes, LLVM unoptimised). Not our bug to report, but: a test that "does nothing" may be this.

## Rules
1. Only after the search gave up on its limits (states or arms). Everything accepted today keeps its path.
2. At least two whole descriptors, at most 64. One whole descriptor beside other rebuildable values looks like a T# assembled from parts; upstream's limit tests use such shapes and require a refusal.
3. Only joins of uniform control flow (Phi), not per-lane picks: upstream's tests require a refusal there too.
4. Off with APS5_STRICT_DESCRIPTOR_WEBS, like the other guesses.
5. T# and S# both split: every pair, still at most 64.

## What would prove it wrong
- A web of a real game whose T# is patched (one dword changed by an operation): compiles and faults at run time instead of being refused. Loud, but not a fix.
- The reads cost: one sample per whole descriptor. 29 reads x 8.
- Evergate's T#s not loaded from memory the plan can capture.

## Steps
- [x] stand-in shader: 8 whole loads, low registers reused on other paths, more than 512 states (strict mode refuses it; main itself still to run)
- [x] change and execution test on Mesa 25.2.8 (right texel for all 8 T#s, fault for each mixture, reload over replaced dwords right)
- [ ] plan test
- [ ] a path not taken whose record is unreadable: compare with main
- [ ] break the change on purpose, each way caught
- [ ] nothing accepted today changes (fingerprints)
- [ ] overlap search, PR text that asks a holder of the capture to replay it
