# Claude's working context for this fork

Notes that keep Claude's AnyPS5 work going across sessions. Cloud containers are wiped and conversations get summarized, so anything worth keeping lives here. This branch is not code and is never merged.

| File | What it holds |
|---|---|
| [STATE.md](STATE.md) | Where each piece of work stands right now, and the ranked "Next" list (TODO.md was folded in on 5 Dec) |
| [COMMENTS.md](COMMENTS.md) | Comments drafted for Stan to post, each with its target link and status |
| [FINDINGS.md](FINDINGS.md) | Measured results and how they were measured, so nothing has to be rerun to be quoted |
| [LOG.md](LOG.md) | Dated history: what was done, decided or dropped, and why |

Stan's copy-ready comment queue (private page): https://claude.ai/artifact/5dwtgX2ohM9439ZDDNMJ9y. To update: edit COMMENTS.md, run `python3 page/refresh.py`, then publish `page/comments.html` to that URL (pass it as `url` from a new session).

Watch list: WATCH.md (read it before every update check).

Rules this work follows (from Stan): never post upstream, open upstream PRs or merge; fork-side work (topic branches, fork PRs, fast-forwarding fork `main`) needs no per-item OK since 4 Dec, but only empirically ready work is pushed, and anything destructive (deleting, force-pushing, closing) is asked first. Never write `#N` in a commit message on the fork: GitHub links it to the upstream issue under Stan's name. Mesa (gitlab.freedesktop.org) forbids AI-written comments, MRs and code comments, so give Stan facts and let him write those himself. A read-only freedesktop token is saved on the AnyPS5Work environment. Measurement tools are on the `bench/compute-shader-cost` branch.
