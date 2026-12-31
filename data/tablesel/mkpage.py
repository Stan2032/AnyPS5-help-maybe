import subprocess,re,html,urllib.parse,datetime
old=subprocess.run(['git','show','50458611530:page/comments.html'],capture_output=True,text=True).stdout
t=re.search(r'<section class="ticket own" id="ppair">.*?\n</section>\n',old,re.S).group(0)
title="fix(shader): store the channels of a table image by RDNA2's DST_SEL rule"
body=open('data/tablesel/pr_body.md').read().rstrip('\n'); branch='fix/shader-table-store-dst-sel'
url='https://github.com/boykopovar/AnyPS5/compare/main...Stan2032:AnyPS5-help-maybe:'+branch+'?quick_pull=1&title='+urllib.parse.quote(title,safe='')+'&body='+urllib.parse.quote(body,safe='')
print('url',len(url)); assert len(url)<8000
t=t.replace('id="ppair"','id="ptablesel"').replace('topic/tools-performance-pair',branch)
t=re.sub(r'<h2>.*?</h2>','<h2>New PR: table image writes put the wrong value in some colour channels</h2>',t,count=1)
t=re.sub(r'<p class="who">.*?</p>',lambda m:'<p class="who"><b>What it fixes:</b> #19096 corrected which value goes in which colour channel, but only when a game writes to an image directly. Through a table of images it is still wrong: an alpha that should be 1 is stored as 0, for example. This gives table writes the same rule. The text says clearly that it wasn&#x27;t tested in a game or on a real graphics card.</p>',t,count=1,flags=re.S)
t=re.sub(r'(<a class="btn" href=")[^"]*(")',lambda m:m.group(1)+html.escape(url)+m.group(2),t,count=1)
oldtitle='feat(tools): capture a perf pull request and its base in one command'
print('old title left',t.count(oldtitle)); t=t.replace(oldtitle,html.escape(title))
tas=re.findall(r'<textarea[^>]*>.*?</textarea>',t,re.S); print('textareas',len(tas),[len(x) for x in tas])
t=re.sub(r'(<textarea[^>]*>)(?=###).*?(</textarea>)',lambda m:m.group(1)+html.escape(body)+m.group(2),t,flags=re.S)
s=open('page/comments.html').read()
now=datetime.datetime.now(datetime.timezone.utc).strftime('%-d %b, %H:%M')
s=re.sub(r'<p class="lead">.*?</p>',f'<p class="lead">One new PR is ready to open. Last checked: {now} UTC.</p>',s,count=1)
a='<h2 class="gh">Do now (0)</h2>\n'; assert s.count(a)==1; s=s.replace(a,'<h2 class="gh">Do now (1)</h2>\n')
e='<p class="empty">Nothing to post or do right now.</p>'; assert s.count(e)==1; s=s.replace(e,'<div class="queue">\n'+t+'</div>')
open('page/comments.html','w').write(s)
v=re.sub(r'href="[^"]{200,}"','href=LONG',t); print(v[:1500]); 
m=re.search(r'href="([^"]{200,})"',t); q=urllib.parse.parse_qs(urllib.parse.urlsplit(html.unescape(m.group(1))).query); print('roundtrip',q['title'][0]==title,q['body'][0]==body)
print('leftover',[w for w in('performance_pair','ppair','capture') if w in t])
