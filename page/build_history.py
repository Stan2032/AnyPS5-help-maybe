"""Rebuild the three posted groups of page/comments.html from the data below.

Add a thread to THREADS or a (date, text, link) entry to an existing one, newest first, then run
    python3 page/build_history.py
It replaces everything between the HISTORY markers and nothing else.
state: open | merged | closed, with the date. link: path under the repository; '' = the thread itself.
"""
import html, os, re
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'comments.html')
R = 'https://github.com/boykopovar/AnyPS5/'
c = '#issuecomment-'
# group, topic, kind, number, author, state, plain title, entries
T = []
def t(*a): T.append(a)
MINE, OTHER, ISSUE = 'mine', 'other', 'issue'
TEX = 'Textures chosen while a shader runs'
FAST = 'Faster shader compiling'
IMG = 'Image formats and copies'
MEM = 'Game and driver memory'
TEST = 'Graphics tests'
TOOL = 'Tools'
CALL = 'Function calls inside shaders'
GAME = "Games that don't run properly yet"
SOFT = 'Tests on the software renderer'

t(MINE, TEX, 'pull', 35184, '', 'open', 'Stop refusing some texture-picking loops', [('1 Jan', 'Opened', '')])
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
  ('3 Dec', 'Branch ready, PR after #28235', c+'7384642338'),
  ('3 Dec', 'Correction for d16_depth_copy', c+'7376929144'),
  ('3 Dec', 'Opened', '')])

GROUPS = [(MINE, 'Your pull requests', [TEX, FAST, IMG, MEM, TEST, TOOL]),
          (OTHER, "Other people's pull requests", [TEX, FAST, MEM, CALL, TEST]),
          (ISSUE, 'Issues and discussions', [GAME, IMG, SOFT])]
e = lambda x: html.escape(x, quote=True)
A = 'target="_blank" rel="noopener"'

def thread(x):
    g, topic, kind, n, who, state, title, entries = x
    url = f'{R}{kind}/{n}'; word = state.split()[0]
    by = {'': '', 'you': 'Your issue'}.get(who, 'by ' + who)
    li = '\n'.join(f'   <li><span class="d">{e(d)}</span><a href="{url}{link}" {A}>{e(text)}</a></li>' for d, text, link in entries)
    return f'''  <article class="thr" id="t{n}">
   <p class="tl"><a href="{url}" {A}>#{n}</a><span class="st {word}">{e(state[0].upper() + state[1:])}</span>{f'<span class="by">{e(by)}</span>' if by else ''}</p>
   <h4>{e(title)}</h4>
   <ul class="links">
{li}
   </ul>
  </article>'''

def build():
    out = []
    for g, name, topics in GROUPS:
        mine = [x for x in T if x[0] == g]
        assert {x[1] for x in mine} == set(topics), (g, {x[1] for x in mine} ^ set(topics))
        opened = sum(x[5] == 'open' for x in mine)
        out.append(f'<details class="group hist" id="h-{g}">\n<summary>{e(name)} ({len(mine)}, {opened} open)</summary>')
        for topic in topics:
            rows = sorted((x for x in mine if x[1] == topic), key=lambda x: -x[3])
            out.append(f' <section class="topic">\n  <h3>{e(topic)}</h3>\n' + '\n'.join(map(thread, rows)) + '\n </section>')
        out.append('</details>')
    return '\n'.join(out)

if __name__ == '__main__':
    assert len({x[3] for x in T}) == len(T)
    s = open(P).read(); a, b = '<!-- HISTORY START -->', '<!-- HISTORY END -->'
    assert s.count(a) == s.count(b) == 1
    s = s[:s.index(a) + len(a)] + '\n' + build() + '\n' + s[s.index(b):]
    open(P, 'w').write(s)
    print(len(T), 'threads,', sum(len(x[7]) for x in T), 'links')
