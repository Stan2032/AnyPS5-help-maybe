"""Rebuild the page's generated parts (title line, Waiting, Posted, detail sheets) from the data below.

After something is posted: add a thread with t(...) or a (date, text, link) entry, newest first; give a new
thread ONE word in WORD; update LANES and NOW when what it waits for changes. Ideas and unposted work live in
plan.py (the Plan view and PLAN.md are made from it). Then run
    python3 page/build_history.py "2 Jan, 01:10 UTC"      (the time everything was last checked)
Tickets to post are written by hand between the POST markers in comments.html; the title counts them.
state: open | merged | closed, with the date. link: path under the repository; '' = the thread itself.
"""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'comments.html')
R = 'https://github.com/boykopovar/AnyPS5/'
c = '#issuecomment-'
# group, topic, kind, number, author, state, plain title, entries
T = []
def t(*a): T.append(a)
MINE, OTHER, ISSUE = 'mine', 'other', 'issue'
TEX = 'Textures'
FAST = 'Speed'
IMG = 'Images'
MEM = 'Memory'
TEST = 'Tests'
TOOL = 'Tools'
CALL = 'Calls'
GAME = 'Games'
SOFT = 'Renderer'

t(MINE, TEX, 'pull', 35184, '', 'merged 2 Jan', 'Stop refusing some texture-picking loops', [('1 Jan', 'Opened', '')])
t(MINE, TEX, 'pull', 35550, '', 'open', 'Load the right texture or sampler when two branches read it at a register offset', [('2 Jan', 'Opened', '')])
t(MINE, TEX, 'pull', 35549, '', 'open', 'Do not stop a shader because of a texture it never uses', [('2 Jan', 'Opened', '')])
t(MINE, TEX, 'pull', 35408, '', 'open', 'Do not refuse a job because of a load the shader skips', [('2 Jan', 'Opened', '')])
t(MINE, TEX, 'pull', 35407, '', 'open', 'Let each lane pick its own texture without a branch', [('2 Jan', 'Opened as a draft', ''), ('2 Jan', 'New text, after fixing a mistake the review bot found', '')])
t(MINE, TEX, 'pull', 28866, '', 'open', 'Compile texture-table loops that some lanes skip (the fix for #28515)', [
  ('28 Dec', 'Reply to IvanFogel on the merge order', c+'8152193710'),
  ('27 Dec', 'Reopened', ''),
  ('26 Dec', 'Closed for now, with a comment', ''),
  ('21 Dec', "Reply to oneandonlydean's cache-format blocker", c+'7911490030'),
  ('19 Dec', 'Conflict cleared, thanks to B-Howell', c+'7865813979'),
  ('18 Dec', 'One-mode commit, thanks to B-Howell', c+'7839474357'),
  ('17 Dec', 'Rebase done, wave64 commit added', c+'7818333891'),
  ('11 Dec', "Update after merging #21776's new version (no direct link)", ''),
  ('6 Dec', 'Partial-quad answer and a gather note', c+'7457724744'),
  ('6 Dec', "CodeRabbit's four Major findings are in #21776's code", c+'7456334281'),
  ('6 Dec', "Updated to #21776's new version", c+'7455028655'),
  ('5 Dec', 'Check that the test fails without the fix, for matiasblancor', c+'7447989310'),
  ('5 Dec', 'Asked for its CI run to be approved', c+'7445470115'),
  ('4 Dec', 'Opened', '')])
t(MINE, FAST, 'pull', 35212, '', 'open', 'Shaders with many memory writes compile faster', [('1 Jan', 'Opened', '')])
t(MINE, FAST, 'pull', 33977, '', 'open', 'Large shaders compile with less work and memory', [
  ('31 Dec', "Reply to videogamer10293's test report", c+'8262310303'), ('28 Dec', 'Opened', '')])
t(MINE, IMG, 'pull', 35376, '', 'open', 'Table image writes round colours the way direct writes do', [
  ('2 Jan', 'Opened as a draft', '')])
t(MINE, IMG, 'pull', 35010, '', 'open', 'Table image writes put the wrong value in some colour channels', [
  ('1 Jan', 'One line in the description corrected', ''), ('31 Dec', 'Opened', '')])
t(MINE, IMG, 'pull', 32972, '', 'merged 27 Dec', 'The d16_depth_copy fix', [('26 Dec', 'Opened', '')])
t(MINE, MEM, 'pull', 33737, '', 'merged 28 Dec', 'Draws can reuse an old copy of game memory', [('27 Dec', 'Opened', '')])
t(MINE, MEM, 'pull', 33522, '', 'closed 27 Dec', 'Fewer memory allocations per draw (duplicate of #33465, which merged)', [('27 Dec', 'Opened', '')])
t(MINE, TEST, 'pull', 35094, '', 'merged 1 Jan', 'Switch 14 skipped graphics tests back on', [('1 Jan', 'Opened', '')])
t(MINE, TEST, 'pull', 33740, '', 'merged 28 Dec', 'Three tests that failed at random on main', [('27 Dec', 'Opened', '')])
t(MINE, TEST, 'pull', 33739, '', 'merged 28 Dec', 'Stop skipping four tests that work again', [('27 Dec', 'Opened', '')])
t(MINE, TEST, 'pull', 33738, '', 'merged 28 Dec', 'Three tests that can fail on a busy machine', [('27 Dec', 'Opened', '')])
t(MINE, TEST, 'pull', 28235, '', 'closed 4 Dec', 'Draw recipe test fails on a busy machine (no longer needed: #29050 fixed it on 6 Dec)', [('4 Dec', 'Closed', ''), ('29 Nov', 'Opened', '')])
t(MINE, TOOL, 'pull', 34931, '', 'merged 1 Jan', 'A tool that compares main and a PR in a real game', [('31 Dec', 'Opened', '')])

t(OTHER, TEX, 'pull', 31953, 'DannyOppenheimer', 'merged 23 Dec', 'Nested texture tables share one size limit', [('23 Dec', 'Linux test results and the merge note', c+'7990221495')])
t(OTHER, TEX, 'pull', 21776, 'relativespace2K', 'merged 1 Jan', 'Texture-picking loops run through image tables', [
  ('23 Dec', 'The NonUniform check THEMANnt asked for (skip count corrected later)', c+'7987192524'),
  ('17 Dec', 'Question on the one-image rule', c+'7818369312'),
  ('10 Dec', "Lane tables fail to compile with main's bindless heap on (no direct link)", ''),
  ('4 Dec', "CodeRabbit's note checked, with a tested fix", c+'7424313447'),
  ('3 Dec', 'Pointer to the Watch Dogs discussion', c+'7387599712')])
t(OTHER, FAST, 'pull', 28861, 'JJenkx', 'merged 9 Dec', 'Keep one memory-lookup loop rolled', [
  ('4 Dec', 'The Mesa fix behind the crash, and what the runner would need', c+'7426436620'),
  ('4 Dec', "The crash also happens on CI's Mesa 26.0.8", c+'7424884361'),
  ('4 Dec', 'Its one-line change crashes 4 tests on lavapipe 25.2.8', c+'7424307733')])
t(OTHER, FAST, 'pull', 28476, '17bryen', 'merged 11 Dec', 'Limit background compiling by free memory', [('3 Dec', 'RADV numbers for its memory estimate', c+'7363520105')])
t(OTHER, FAST, 'pull', 28469, '17bryen', 'merged 11 Dec', 'Smaller texture-table reads', [
  ('6 Dec', 'Where the dst_sel compares come from', c+'7464498699'), ('2 Dec', 'The write side and RADV compile time', c+'7347430848')])
t(OTHER, FAST, 'pull', 22944, 'Ketz7', 'merged 20 Dec', 'Track memory writes without a hash table', [('30 Nov', 'RADV numbers (no direct link)', '')])
t(OTHER, MEM, 'pull', 33465, 'ciurlaro', 'merged 27 Dec', 'Fewer memory allocations per draw', [('28 Dec', 'Evidence from your closed #33522', c+'8154202904')])
t(OTHER, MEM, 'pull', 28316, 'peacocksir', 'merged 8 Dec', 'Order some shared-memory accesses correctly', [('5 Dec', 'Its test is skipped on lavapipe after #28967', c+'7437349890')])
t(OTHER, CALL, 'pull', 29281, 'Remi-Bon', 'merged 24 Dec', 'Merge several table calls in one shader', [
  ('21 Dec', "Fix for CodeRabbit's callee-SCC finding", c+'7913427362'),
  ('19 Dec', 'Call-site check before the table read', c+'7864434753'),
  ('19 Dec', 'SCC refusal fix', c+'7858875957'),
  ('18 Dec', 'Refuse instead of throw for the branch range', c+'7847994746'),
  ('18 Dec', 'Lavapipe test of the merged path', c+'7846558932')])
t(OTHER, TEST, 'pull', 32147, 'maxcurzi', 'merged 23 Dec', 'The fix for your issue #32136', [('23 Dec', 'Confirmed on four lavapipe versions', c+'7988314042')])
t(OTHER, TEST, 'pull', 29202, 'maxcurzi', 'merged 6 Dec', 'Skip 64-bit float rows the device flushes', [('6 Dec', 'Lavapipe results and the check_skips catch', c+'7454113325')])
t(OTHER, TEST, 'pull', 28967, 'oneandonlydean', 'merged 5 Dec', 'Skip five tests where the device lacks a feature', [('4 Dec', 'One of the skips would hide a real bug', c+'7424893587')])

t(ISSUE, GAME, 'issues', 28515, 'keksimusmaximus', 'open', 'PPSA01859: shader error "GetImageResource dword 0"', [
  ('3 Dec', 'Reply to eudaryon and oneandonlydean', c+'7395120331'),
  ('3 Dec', "oneandonlydean's request (theirs)", c+'7393674050'),
  ('3 Dec', "eudaryon's result (theirs)", c+'7393089970'),
  ('3 Dec', 'What fails, and the branch to test', c+'7387160360'),
  ('2 Dec', 'Asked for the .req file', c+'7360879252'),
  ('2 Dec', 'Asked for the failing shader', c+'7345237249')])
t(ISSUE, GAME, 'discussions', 21176, '', 'discussion', 'Watch Dogs: Legion', [
  ('4 Dec', 'The shader gets through; asked Pinos4uro to try the game', '#discussioncomment-20134793'),
  ('3 Dec', 'Follow-up after replaying the shader', '#discussioncomment-20115874'),
  ('3 Dec', "Heads-up for #21776's author", '#discussioncomment-20115590')])
t(ISSUE, GAME, 'issues', 13538, 'Tamalero', 'open', 'Ratchet & Clank: a shader RADV cannot compile', [
  ('4 Dec', "Where RADV's memory goes, and a patch for Tamalero", c+'7416017778'),
  ('2 Dec', 'Reply to Tamalero and dantdmdarealguy', c+'7360743247'),
  ('1 Dec', 'The same shaders on your GTX 1050', c+'7317119543'),
  ('1 Dec', "Getting past the crash on today's Mesa (edited the same day)", c+'7312094575'),
  ('1 Dec', 'The one-line RADV fix and the Mesa re-test', c+'7311086629')])
t(ISSUE, GAME, 'issues', 7345, 'medazizmakni2010-ctrl', 'open', 'Resident Evil 4 (PPSA07412): shader error', [
  ('17 Dec', 'Test request for #28866', c+'7818346998'), ('4 Dec', 'Asked for the failed shader', c+'7408188078')])
t(ISSUE, IMG, 'issues', 28200, 'akkadbakkad89', 'closed 30 Nov', 'Frame dumps came out black', [('29 Nov', "What the other fix doesn't cover", c+'7264466703')])
t(ISSUE, SOFT, 'issues', 32136, 'you', 'closed 23 Dec', 'The f64 div_scale test fails from Mesa 26.1 on', [('23 Dec', 'Opened', '')])
t(ISSUE, SOFT, 'issues', 30095, 'you', 'closed 11 Dec', 'Three flat_apertures tests crash before Mesa 26.2', [
  ('11 Dec', 'The skip is no longer needed', c+'7626108210'), ('10 Dec', 'Opened', '')])
t(ISSUE, SOFT, 'issues', 29543, 'you', 'open', 'A bindless table test crashes on lavapipe', [
  ('15 Dec', 'Answer to oneandonlydean\'s "any update?"', c+'7710697353'), ('7 Dec', 'Opened', '')])
t(ISSUE, SOFT, 'issues', 28761, 'you', 'closed 6 Dec', 'Six tests fail from Mesa 26.1 on', [
  ('6 Dec', 'The d16 test is still broken after the issue closed', c+'7466548653'),
  ('4 Dec', 'Reply to Plyxen: the 13 failures have another cause', c+'7424876182'),
  ('3 Dec', "oneandonlydean's answer (theirs)", c+'7384996297'),
  ('3 Dec', 'Branch done, PR after #28235', c+'7384642338'),
  ('3 Dec', 'Correction for d16_depth_copy', c+'7376929144'),
  ('3 Dec', 'Opened', '')])

WORD = {35550: 'Branches', 35549: 'Pointers', 35408: 'Skipped', 35407: 'Choice', 35376: 'Rounding', 35184: 'Loops', 28866: 'Lanes', 35212: 'Writes', 33977: 'Headers', 35010: 'Channels', 32972: 'Depth',
        33737: 'Snapshots', 33522: 'Allocations', 35094: 'Unskip', 33740: 'Queue', 33739: 'Bounds', 33738: 'Busy',
        28235: 'Recipe', 34931: 'Compare',
        31953: 'Nesting', 21776: 'Tables', 28861: 'Rolling', 28476: 'Budget', 28469: 'Reads', 22944: 'Tracking',
        33465: 'Allocations', 28316: 'Ordering', 29281: 'Merging', 32147: 'Division', 29202: 'Flushing', 28967: 'Skips',
        28515: 'PPSA01859', 21176: 'Watch Dogs', 13538: 'Ratchet', 7345: 'Resident Evil', 28200: 'Dumps',
        32136: 'Division', 30095: 'Apertures', 29543: 'Bindless', 28761: 'Mesa'}
NOW = {35550: 'Waiting for a maintainer to review it.',
       35549: 'Waiting for a maintainer to review it. Evergate and Computed build on it.',
       35408: 'Waiting for a maintainer to review it.',
       35407: 'A draft until #34602 (by oneandonlydean) merges. Then I update it, test it again, and tell you when to press Ready for review.',
       35376: 'A draft until Channels merges. Then I update it, test it again, and tell you when to press Ready for review.',
       28866: 'The maintainers will merge main into it. Nothing for you to do.',
       35010: "Waiting for a review. B-Howell's test on an RTX 4080 SUPER passed.",
       35212: 'fromthemoonx looked at it and found no fault. It still needs before-and-after numbers from a real game.',
       33977: 'Needs before-and-after numbers from a real game, then a review.',
       28515: 'Lanes should fix it once that merges. eudaryon already reached the game with it.',
       7345: 'Needs someone with the game to try it with Lanes.',
       13538: 'Still open. No news since 9 December.',
       29543: 'One test stays skipped until a Mesa fix (MR 45970) is released.',
       21176: 'The shader fix is written and waits for Lanes.'}
LINKED = [(35549, 35550), (35549, 35408), (35407, 28866), (35376, 35010), (28866, 21776), (28866, 28515), (28866, 7345), (28866, 21176), (21776, 21176), (33522, 33465), (32147, 32136),
          (32972, 28761), (28967, 28316), (28967, 33739), (28316, 33739), (28861, 30095), (34931, 33977), (34931, 35212),
          (35212, 13538), (13538, 28469)]
# (thread or plan.py key, what it needs, 'then' = builds on the step above it); dashed = not posted yet
LANES = [('Textures', [(35549, 'Needs a review', ''), (35550, 'Needs a review', ''), (35408, 'Needs a review', ''), (35407, 'Draft, waits for #34602', ''), (28866, 'Maintainers merge main', ''), (21176, 'Held for Lanes', 'then')]),
         ('Images', [(35010, 'Needs a review', ''), (35376, 'Draft, waits for Channels', 'then'), ('stores', 'Held for Channels', '')]),
         ('Speed', [(33977, 'Needs game numbers', ''), (35212, 'Needs game numbers', '')]),
         ('Coming', [('evergate', 'Full test run first', ''), ('computed', 'Full test run first', '')])]
GROUPS = [(MINE, 'Yours', 'Your pull request', [TEX, FAST, IMG, MEM, TEST, TOOL]),
          (OTHER, 'Others', 'Pull request by ', [TEX, MEM, FAST, CALL, TEST]),
          (ISSUE, 'Issues', 'Issue by ', [GAME, IMG, SOFT])]
e = lambda x: html.escape(x, quote=True)
A = 'target="_blank" rel="noopener"'
BY = {x[3]: x for x in T}
word = lambda x: x[5].split()[0]
live = lambda x: word(x) in ('open', 'discussion')

def row(x):
    w = 'open' if live(x) else word(x)
    return f'<button class="row" type="button" data-open="{x[3]}"><b>{e(WORD[x[3]])}</b><span class="st {w}">#{x[3]} {w}</span></button>'

def sheet(x):
    g, topic, kind, n, who, state, title, entries = x
    url = f'{R}{kind}/{n}'
    role = 'Your pull request' if g == MINE else f'Pull request by {who}' if g == OTHER else 'Discussion' if kind == 'discussions' else 'Your issue' if who == 'you' else f'Issue by {who}'
    meta = ' · '.join([role] + ([] if kind == 'discussions' else [state[0].upper() + state[1:]]))
    li = ''.join(f'<li><span>{e(d)}</span><a href="{url}{link}" {A}>{e(text)}</a></li>' for d, text, link in entries)
    near = sorted({b if a == n else a for a, b in LINKED if n in (a, b)}, reverse=True)
    chips = f'<h4>Connected</h4><p class="chips">{"".join(f"""<button type="button" data-open="{m}">{e(WORD[m])} <span>#{m}</span></button>""" for m in near)}</p>' if near else ''
    now = f'<p class="nowline"><b>Now</b>{e(NOW[n])}</p>' if n in NOW else ''
    return (f'<dialog id="t{n}" aria-labelledby="h{n}"><div class="sheet"><div class="top"><h3 id="h{n}">{e(WORD[n])}</h3><button class="x" type="button" aria-label="Close">Close</button></div>'
            f'<p class="full">{e(title)}</p><p class="meta">{e(meta)}</p>{now}<a class="btn" href="{url}" {A}>Open #{n} on GitHub</a>'
            f'<h4>Comments and changes</h4><ul>{li}</ul>{chips}</div></dialog>')

def soon(k):
    i = plan.P[k]; stage = {a: b for a, b, _ in plan.STAGES}[i['stage']]
    part = lambda name, text: f'<h4>{name}</h4><p class="say">{e(text)}</p>' if text else ''
    chips = f'<h4>Connected</h4><p class="chips">{"".join(f"""<button type="button" data-open="{m}">{e(WORD[m])} <span>#{m}</span></button>""" for m in i["links"])}</p>' if i['links'] else ''
    return (f'<dialog id="t{k}" aria-labelledby="h{k}"><div class="sheet"><div class="top"><h3 id="h{k}">{e(i["word"])}</h3><button class="x" type="button" aria-label="Close">Close</button></div>'
            f'<p class="full">{e(i["title"])}</p><p class="meta">{e(stage)} · checked {e(i["checked"])}</p><p class="nowline"><b>Next step</b>{e(i["step"])}</p>'
            + part('Why', i['why']) + part('Needs', i['needs']) + part('Wrong if', i['wrong']) + chips + '</div></dialog>')

def plan_view():
    out = ['<section class="plan" id="plan"><div class="wrap"><p class="hint">Ideas, not promises. I check each one again before starting it. Tap a name for the details.</p><div class="stages">']
    for key, name, note in plan.STAGES:
        items = [(k, i) for k, i in plan.P.items() if i['stage'] == key]
        cards = ''.join(f'<button class="card" type="button" data-open="{k}"><b>{e(i["word"])}</b><span>{e(i["title"])}</span></button>' for k, i in items)
        out.append(f'<div class="stage {key}"><h2>{name}</h2><p class="hint">{note}</p><div class="cards">{cards}</div></div>')
    out.append('</div><h2 class="helph">Help</h2><p class="hint">What would help me most. All optional.</p><div class="help">' + ''.join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in plan.HELP) + '</div></div></section>')
    return '\n'.join(out)

def plan_text():
    out = ['# Plan', '', 'Made from `page/plan.py` by `page/build_history.py`; edit that file, not this one. Ideas, not promises: check each item live before starting it.']
    for key, name, note in plan.STAGES:
        out += ['', f'## {name}', f'{note}.', '']
        for i in plan.P.values():
            if i['stage'] == key:
                out.append(f"- **{i['word']}** (checked {i['checked']}): {i['title']}. {i['why']} *Next step:* {i['step']}" + (f" *Needs:* {i['needs']}" if i['needs'] else '') + (f" *Wrong if:* {i['wrong']}" if i['wrong'] else '') + (' *Threads:* ' + ', '.join(f'#{n}' for n in i['links']) if i['links'] else ''))
    out += ['', '## Help', ''] + [f'- **{a}:** {b}' for a, b in plan.HELP]
    return '\n'.join(out) + '\n'

def step(k, need, then):
    name = plan.P[k]['word'] if k in plan.P else WORD[k]
    own = k in plan.P or BY[k][0] != MINE
    return ('<p class="then">↓ then</p>' if then else '') + f'<button class="step{" own" if own else ""}" type="button" data-open="{k}"><b>{e(name)}</b><span>{e(need)}</span></button>'

def build():
    out = ['<div class="board-view">', '<section class="wait"><div class="wrap">', f'<h2>Waiting</h2>', '<div class="lanes">']
    out += [f'<div class="lane"><h3>{e(t_)}</h3>{"".join(step(*s_) for s_ in steps)}</div>' for t_, steps in LANES]
    out += ['</div></div></section>', '<section class="posted"><div class="wrap">', '<h2>Posted</h2><p class="hint">Tap any name for its details and links.</p>', '<div class="board">']
    for g, name, _, topics in GROUPS:
        mine = [x for x in T if x[0] == g]
        assert {x[1] for x in mine} == set(topics), (g, {x[1] for x in mine} ^ set(topics))
        out.append(f'<div class="col" id="h-{g}"><h3>{name}<span>{sum(map(live, mine))} open of {len(mine)}</span></h3><div class="boxes">')
        for topic in topics:
            rows = sorted((x for x in mine if x[1] == topic), key=lambda x: (not live(x), -x[3]))
            out.append(f'<div class="box"><h4>{e(topic)}</h4>{"".join(map(row, rows))}</div>')
        out.append('</div></div>')
    out += ['</div></div></section>', '</div>', plan_view()] + [sheet(x) for x in T] + [soon(k) for k in plan.P]
    return '\n'.join(out)

def between(s, a, b, new):
    assert s.count(a) == s.count(b) == 1, a
    return s[:s.index(a) + len(a)] + new + s[s.index(b):]

if __name__ == '__main__':
    assert len(BY) == len(T) and set(WORD) == set(BY)
    assert set(NOW) == {n for n, x in BY.items() if live(x)}, set(NOW) ^ {n for n, x in BY.items() if live(x)}
    assert all(a in BY and b in BY for a, b in LINKED)
    assert {n for n, x in BY.items() if x[0] == MINE and live(x)} <= {s_[0] for _, st in LANES for s_ in st}
    assert {s_[0] for _, st in LANES for s_ in st if isinstance(s_[0], str)} <= set(plan.P) and all(n in BY for i in plan.P.values() for n in i['links'])
    s = open(P).read()
    post = s[s.index('<!-- POST START -->'):s.index('<!-- POST END -->')].count('<section class="ticket')
    s = between(s, '<!-- TITLE START -->', '<!-- TITLE END -->', 'Nothing to post' if not post else f'{post} to post')
    if len(sys.argv) > 1: s = between(s, '<!-- CHECKED START -->', '<!-- CHECKED END -->', e(sys.argv[1]))
    s = between(s, '<!-- HISTORY START -->', '<!-- HISTORY END -->', '\n' + build() + '\n')
    open(P, 'w').write(s)
    open(os.path.join(os.path.dirname(os.path.dirname(P)), 'PLAN.md'), 'w').write(plan_text())
    print(post, 'to post,', len(T), 'threads,', sum(len(x[7]) for x in T), 'links,', len(plan.P), 'plan items')
