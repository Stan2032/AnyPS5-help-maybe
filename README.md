# Claude's working context for this fork

Notes that keep Claude's AnyPS5 work going across sessions. Cloud containers are wiped and conversations get summarized, so anything worth keeping lives here. This branch is not code and is never merged.

| File | What it holds |
|---|---|
| [PLAN.md](PLAN.md) | Everything worth doing: now, next, held, ideas, dropped. Made from `page/plan.py`, which is also the Plan view of Stan's page; edit that file only. Ideas, not orders: check an item live before starting it |
| [STATE.md](STATE.md) | Where each piece of work stands right now, and the ranked "Next" list (TODO.md was folded in on 5 Dec) |
| [COMMENTS.md](COMMENTS.md) | Comments drafted for Stan to post, each with its target link and status |
| [FINDINGS.md](FINDINGS.md) | Measured results and how they were measured, so nothing has to be rerun to be quoted |
| [LOG.md](LOG.md) | Dated history: what was done, decided or dropped, and why |

Stan's copy-ready comment queue (private page): https://claude.ai/artifact/5dwtgX2ohM9439ZDDNMJ9y. Layout since 2 Jan 2027, asked for by Stan (easy to scan, one word per thing, boxes side by side): the title says how much there is to post; **Post** holds the tickets, written by hand between the POST markers of `page/comments.html`; **Waiting** shows what each open PR needs and what builds on it; **Posted** has three columns (Yours, Others, Issues) with one-word topic boxes; tapping a name opens its details. All but the tickets comes from `page/build_history.py`: `t(...)` per thread, `WORD` (one word each), `NOW` (every open thread), `LANES` and `SOON` (waiting and unposted work), `LINKED` (connections). Edit there, run `python3 page/build_history.py "2 Jan, 01:10 UTC"`, check with `node data/page-tools/shot.js $PWD/page/comments.html <folder>`, then publish `page/comments.html` to that artifact.

Watch list: WATCH.md (read it before every update check).

Before a comment reaches Stan's "Do now" list (Stan, 23 Dec: slower, more checks before deciding what to say):
1. **Need.** Name who is waiting for it and what changes if we stay silent. If nothing changes, don't draft it.
2. **Exact words.** Quote the line it answers and label it: question, suggestion, request or blocker. If only a page summary is available, ask Stan to paste the text.
3. **Evidence.** Each claim maps to a log line. Give passed and skipped separately, confirm the test that matters ran, and say what a control covered.
4. **Attack it.** Try to break our own suggestion with inputs it should reject, before suggesting it.
5. **Second look, separate from drafting.** Re-check every claim, the live thread and the overlap scan against fresh evidence before "Do now". No fixed waiting time (Stan, 27 Dec: "don't worry about the 'only one post a day'... Just only give me posts if it's emeperically ready").  Since 1 Jan 2027 the word "ready" is not used: say what was checked, what was not, and what would prove it wrong (GAPS.md).
6. **Bundle.** No series of small comments on one thread; no daily limit since 27 Dec.

Rules this work follows (from Stan): never post upstream, open upstream PRs or merge; fork-side work (topic branches, fork PRs, fast-forwarding fork `main`) needs no per-item OK since 4 Dec, but only empirically ready work is pushed, and anything destructive (deleting, force-pushing, closing) is asked first. Never write `#N` in a commit message on the fork: GitHub links it to the upstream issue under Stan's name. Mesa (gitlab.freedesktop.org) forbids AI-written comments, MRs and code comments, so give Stan facts and let him write those himself. A read-only freedesktop token is saved on the AnyPS5Work environment. Measurement tools are on the `bench/compute-shader-cost` branch.
