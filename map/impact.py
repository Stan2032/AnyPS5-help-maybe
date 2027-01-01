#!/usr/bin/env python3
"""Which recent main commits touch something a piece of our work depends on?

impact.py REPO RANGE ITEM_BASE..ITEM_HEAD [--expect COMMIT] [--top N]

A commit scores by the rare identifiers its changed lines share with the item's diff
(changed and neighbouring lines), plus the files both edit. Nothing is tuned by hand, so
--expect can measure it: it prints where a commit known to have mattered ranks.
"""
import argparse, collections, math, re, subprocess

WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]{6,}")
ROOTS = ["core/shader", "core/libs/prx/libSceAgcDriver", "tools", "CMakeLists.txt"]


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, errors="replace", check=True).stdout


def identifiers(patch, context):
    words, files = set(), set()
    for line in patch.splitlines():
        if line.startswith(("+++ b/", "--- a/")):
            files.add(line[6:])
        elif line[:1] in "+-" or (context and line[:1] == " "):
            words.update(WORD.findall(line))
    return words, files


def rarity(repo, ref):
    counts = collections.Counter()
    total = 0
    seen = collections.defaultdict(set)
    for row in git(repo, "grep", "-oE", "[A-Za-z_][A-Za-z0-9_]{6,}", ref, "--", *ROOTS).splitlines():
        _, path, word = row.split(":", 2)
        seen[path].add(word)
    for words in seen.values():
        total += 1
        counts.update(words)
    return counts, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo"); ap.add_argument("range"); ap.add_argument("item")
    ap.add_argument("--expect", action="append", default=[]); ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()
    base, head = a.item.split("..")
    words, files = identifiers(git(a.repo, "diff", "-U8", base, head, "--", *ROOTS), True)
    counts, total = rarity(a.repo, a.range.split("..")[0])
    weight = {w: math.log(total / counts[w]) for w in words if counts[w] and not w.isupper()}
    rows = []
    log = git(a.repo, "log", "--first-parent", "-m", "-p", "-U0", "--format=%x01%h%x02%ad%x02%s", "--date=format:%m-%d %H:%M", a.range, "--", *ROOTS)
    for entry in log.split("\x01")[1:]:
        top, _, patch = entry.partition("\n")
        commit, date, subject = top.split("\x02")
        touched, edited = identifiers(patch, False)
        shared = sorted(touched & weight.keys(), key=lambda w: -weight[w])
        same = files & edited
        score = sum(weight[w] for w in shared[:12]) + 4 * len(same)
        if score:
            rows.append((score, commit, date, subject, shared[:5], sorted(f.rsplit("/", 1)[-1] for f in same)))
    rows.sort(key=lambda r: -r[0])
    print(f"{sum(1 for r in rows if r[5])} share a file; {len(rows)} of {log.count(chr(1))} commits under our folders share something with the item ({len(weight)} identifiers)")
    for i, (score, commit, date, subject, shared, same) in enumerate(rows, 1):
        hit = any(commit.startswith(e[:9]) or e.startswith(commit) for e in a.expect)
        if i <= a.top or hit:
            print(f"{'>>' if hit else '  '}{i:4} {score:6.1f} {commit} {date} {subject[:78]} | files {','.join(same) or '-'} | {' '.join(shared)}")


main()
