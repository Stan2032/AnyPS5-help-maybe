# move drafted PRs from "Waiting" to "Do now" on page/comments.html
import html,re,sys,urllib.parse,subprocess
p='page/comments.html'; s=open(p).read(); now=sys.argv[1]
E=html.escape
T=[('ppr4','wpr4','topic/agc-draw-snapshot-epoch-zero','fix(agc): do not reuse a draw snapshot noted without a collect epoch','data/pr4/pr_body.md',
 'New PR: draws can reuse an old copy of game memory',
 '<b>What it fixes:</b> when the driver has no way to tell that the game changed some memory, it could keep drawing with the copy from before. One small change in the driver, plus a test that fails without it.'),
('prace','wrace','fix/agc-tests-idle-store-race','test(agc): keep the idle store out of three pending-image tests','data/race/pr_body.md',
 'New PR: three tests that can fail on a busy machine',
 '<b>What it fixes:</b> a background worker sometimes finishes work the tests expect to find unfinished. Only test files change.'),
('pflat','wflat','fix/agc-flat-lds-bounds-run-on-lavapipe','test(agc): run the flat aperture tests that lavapipe no longer needs to skip','data/flat/pr_body.md',
 'New PR: stop skipping four tests that work again',
 '<b>What it does:</b> these tests are switched off on the software graphics driver because they used to fail there. They now pass on all three versions I tried.')]
out=[]
for i,(id,old,branch,title,body,h,why) in enumerate(T,1):
    b=open(body).read().rstrip('\n'); q=urllib.parse.quote
    url=f'https://github.com/boykopovar/AnyPS5/compare/main...Stan2032:AnyPS5-help-maybe:{branch}?quick_pull=1&title={q(title,safe="")}&body={q(b,safe="")}'
    print(id,'url length',len(url)); assert len(url)<8000
    out.append(f'''<section class="ticket own" id="{id}">
 <div class="head"><div class="num">{i}</div><div>
  <span class="stamp">Ready</span>
  <h2>{E(h)}</h2>
  <p class="who">{why}</p>
 </div></div>
 <ol class="steps"><li>Press <b>Open PR form</b>. Check that it says base <code>main</code> and head <code>{E(branch)}</code>, then press <b>Create pull request</b>.</li><li>If the form is empty, copy the title and text from below.</li><li>Tell me, and I&#x27;ll watch it.</li></ol>
 <div class="actions"><a class="btn" href="{E(url)}" target="_blank" rel="noopener">Open PR form</a><button class="btn ghost" data-copy="{id}t">Copy title</button><button class="btn ghost" data-copy="{id}b">Copy text</button><span class="copied" role="status"></span></div>
 <textarea id="{id}t" readonly rows="2" aria-label="PR title">{E(title)}</textarea>
 <textarea id="{id}b" readonly rows="18" aria-label="PR text">{E(b)}</textarea>
</section>''')
    s,k=re.subn(rf'<section class="ticket" id="{old}">.*?</section>\n','',s,flags=re.S); assert k==1
s=s.replace('<p class="empty">Nothing to post or do right now.</p>','<div class="queue">\n'+'\n'.join(out)+'\n</div>',1)
s=s.replace('<h2 class="gh">Do now (0)</h2>',f'<h2 class="gh">Do now ({len(T)})</h2>',1)
s=re.sub(r'<p class="lead">.*?</p>',f'<p class="lead">Three pull requests are ready to open, in any order. Last checked: {now}.</p>',s,1,flags=re.S)
s=s.replace('<summary>Waiting: not ready yet (3)</summary>','<summary>Waiting: not ready yet (0)</summary>',1)
s=s.replace('<p class="gnote">Each one says what it&#x27;s waiting for. Don&#x27;t post these yet; I&#x27;ll move them to &ldquo;Do now&rdquo; when they&#x27;re ready.</p>','<p class="gnote">Nothing is waiting here right now.</p>',1)
open(p,'w').write(s)
