# rebuild link + copy boxes of ready PR tickets from data/*/pr_body.md
import html,re,sys,urllib.parse
p='page/comments.html'; s=open(p).read(); q=lambda x:urllib.parse.quote(x,safe='')
for id,f in (('ppr4','pr4'),('prace','race'),('pflat','flat'),('pdma','dma'),('phdr','hdrpr')):
    m=re.search(rf'<section class="ticket own" id="{id}">.*?</section>',s,re.S)
    if not m: print(id,'not on the page'); continue
    sec=m.group(0); b=open(f'data/{f}/pr_body.md').read().rstrip('\n'); t=html.unescape(re.search(rf'id="{id}t"[^>]*>(.*?)</textarea>',sec,re.S).group(1))
    br=re.search(r'AnyPS5-help-maybe:([^?]+)\?',sec).group(1)
    url=f'https://github.com/boykopovar/AnyPS5/compare/main...Stan2032:AnyPS5-help-maybe:{br}?quick_pull=1&title={q(t)}&body={q(b)}'; assert len(url)<8000
    n=re.sub(r'(class="btn" href=")[^"]+',lambda k:k.group(1)+html.escape(url),sec,count=1)
    n=re.sub(rf'(id="{id}b"[^>]*>).*?(</textarea>)',lambda k:k.group(1)+html.escape(b)+k.group(2),n,flags=re.S)
    s=s.replace(sec,n); print(id,'changed' if n!=sec else 'same',len(url))
if len(sys.argv)>1: s=re.sub(r'Last checked: [^.<]*',f'Last checked: {sys.argv[1]}',s,count=1)
open(p,'w').write(s)
