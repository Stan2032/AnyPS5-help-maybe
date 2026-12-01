# Comments for Stan

Every comment has one target link and a status. Before it goes to Stan, re-read the live page and recheck every number against FINDINGS.md.

Statuses: **drafting** (still being measured or worded), **ready** (checked and ready to post), **posted**, **dropped**.

---

## 1. #22944: RADV numbers — posted 2026-11-30
https://github.com/boykopovar/AnyPS5/pull/22944

- **What it covers.** Our numbers were taken at head ac8141c76cc. The head has since moved to 6c246d9, after CodeRabbit's minor points.
- **Possible follow-up**, only if one of these happens:
  - remeasuring 6c246d9 changes the numbers;
  - someone asks.
- **Plan.** Remeasure before claiming anything new.

---

## 2. #13538: where RADV spends the time and memory, and which loop matters — drafting
https://github.com/boykopovar/AnyPS5/issues/13538

**Waiting on:**
- the per-loop results (u_search, u_page, 16_8_1);
- a decision on whether a DontUnroll change is worth a PR.

**Must stay honest about:**
- These are synthetic programs.
- The real titles die in `copy_prop_vars`; ours peak in ACO.
- The measurements are compile-only, through the drm-shim.
- gccody's Nov 30 RTX 3080 report says NVIDIA also stalls. Our numbers say nothing about NVIDIA.

**Draft:**

```markdown
(not written yet: needs the per-loop numbers)
```

---

## 3. Mesa: lavapipe does an unmasked scalar load for a uniform global address — candidate
Target: https://gitlab.freedesktop.org/mesa/mesa/-/issues (Stan would file it; Claude cannot).

- **Needs** a minimal SPIR-V repro, small enough to attach, and a check against current Mesa `main`. Our evidence so far is from 25.2.8.
- **Why it matters.** It is the reason AnyPS5 cannot mark the outer BDA lookup loop DontUnroll, and probably why its GPU-only BDA fault tests skip on CPU.
