"""Write one "new PR" ticket between POST START and POST END of comments.html.
ticket(id, number, heading, who_lines, branch, title, body_file, draft=False, extra_steps=()) returns the HTML; put_all([...]) writes it.
The form link and the text boxes come from the same body file, and check() proves it.
"""
import html, re, urllib.parse, pathlib
HERE = pathlib.Path(__file__).parent
FORM = 'https://github.com/boykopovar/AnyPS5/compare/main...Stan2032:AnyPS5-help-maybe:{}?quick_pull=1&title={}&body={}'
def ticket(id, number, heading, who, branch, title, body_file, draft=False, after=()):
    body = pathlib.Path(body_file).read_text().strip() + '\n'
    assert 'TOFILL' not in body and 'TO FILL' not in body, 'unfilled text'
    q = lambda s: urllib.parse.quote(s, safe='')
    url = FORM.format(branch, q(title), q(body)); short = len(url) < 8000
    if not short: url = FORM.format(branch, q(title), '')
    press = ('press the small arrow on the green button, choose <b>Create draft pull request</b>, then press the button' if draft else 'press <b>Create pull request</b>')
    steps = [f'Press <b>Open PR form</b>. Check that it says base <code>main</code> and head <code>{html.escape(branch)}</code>, then {press}.',
             'If the form is empty, copy the title and text from below.' if short else 'Press <b>Copy text</b> and paste it into the form: this text is too long to fill in by itself.', *after]
    who = '\n'.join(f'  <p class="who"><b>{a}</b> {b}</p>' for a, b in who)
    return f'''<section class="ticket own" id="{id}">
 <div class="head"><div class="num">{number}</div><div>
  <span class="stamp">Checked, gaps below</span>
  <h2>{heading}</h2>
{who}
 </div></div>
 <ol class="steps">{''.join(f'<li>{s}</li>' for s in steps)}</ol>
 <div class="actions"><a class="btn" href="{html.escape(url)}" target="_blank" rel="noopener">Open PR form</a><button class="btn ghost" data-copy="{id}t">Copy title</button><button class="btn ghost" data-copy="{id}b">Copy text</button><span class="copied" role="status"></span></div>
 <textarea id="{id}t" readonly rows="2" aria-label="PR title">{html.escape(title)}</textarea>
 <textarea id="{id}b" readonly rows="18" aria-label="PR text">{html.escape(body)}</textarea>
</section>
'''
def edit(id, number, heading, who, pr, body_file, after=()):
    """Replace the text of an open PR: no form link, one text box."""
    body = pathlib.Path(body_file).read_text().strip() + '\n'
    assert 'TOFILL' not in body and 'TO FILL' not in body, 'unfilled text'
    steps = ['Press <b>Open the PR</b>. On the first post, press the three dots, then <b>Edit</b>.', 'Press <b>Copy text</b> here, replace everything in the box with it, and press <b>Update comment</b>.', *after]
    who = '\n'.join(f'  <p class="who"><b>{a}</b> {b}</p>' for a, b in who)
    return f'''<section class="ticket own" id="{id}">
 <div class="head"><div class="num">{number}</div><div>
  <span class="stamp">Checked, gaps below</span>
  <h2>{heading}</h2>
{who}
 </div></div>
 <ol class="steps">{''.join(f'<li>{s}</li>' for s in steps)}</ol>
 <div class="actions"><a class="btn" href="https://github.com/boykopovar/AnyPS5/pull/{pr}" target="_blank" rel="noopener">Open the PR</a><button class="btn ghost" data-copy="{id}b">Copy text</button><span class="copied" role="status"></span></div>
 <textarea id="{id}b" readonly rows="18" aria-label="PR text">{html.escape(body)}</textarea>
</section>
'''
def check(t):
    if 'compare/main...' not in t: return 'edit', True
    url = html.unescape(re.search(r'class="btn" href="([^"]*)"', t).group(1)); box = [html.unescape(b) for b in re.findall(r'<textarea[^>]*>(.*?)</textarea>', t, re.S)]
    got = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query, keep_blank_values=True)
    assert got['title'][0] == box[0], 'title differs'
    assert got['body'][0] in ('', box[1]), 'body differs'
    return len(url), bool(got['body'][0])
def put_all(tickets):
    p = HERE / 'comments.html'; s = p.read_text()
    a = s.index('<!-- POST START -->') + len('<!-- POST START -->'); b = s.index('<!-- POST END -->')
    for t in tickets: print('ticket', check(t))
    p.write_text(s[:a] + '\n' + ''.join(tickets) + s[b:])
