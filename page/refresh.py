import html
import os; P=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(P,'..','COMMENTS.md')).read()
sec=s[s.index('## 2. #13538'):]
c=sec[sec.index('```markdown\n')+12:sec.index('\n```',sec.index('```markdown\n'))]
p=open(P+'/comments.html').read()
i=p.index('<textarea id="t13538"'); j=p.index('>',i)+1; k=p.index('</textarea>',j)
p=p[:j]+html.escape(c)+p[k:]
if 'id="mesa16737"' in p:
    a=p.index('<section class="ticket own" id="mesa16737">'); b=p.index('</section>',a)+len('</section>')
    p=p[:a]+p[b:]
old='<p class="lead">One ready to paste, one to write yourself. Everything was checked against the live pages on 1 Dec 2026; I recheck before each one is due.</p>'
new="<p class=\"lead\">One ready to paste. Checked against the live pages on 1 Dec 2026; I recheck before each one is due. Mesa's GitLab is left to Tamalero, who owns that report.</p>"
p=p.replace(old,new)
open(P+'/comments.html','w').write(p)
print('mesa' in p.lower().split('mesa\'s gitlab')[0][-50:], 'id="mesa16737"' in p, 'Tamalero, the re-test' in p)
