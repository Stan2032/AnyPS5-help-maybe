# usage: stale.py <build dir> <since epoch> [name regex]: tests whose command names a file in the build tree older than <since>
import re,glob,sys,os
B=os.path.abspath(sys.argv[1]); since=float(sys.argv[2]); rx=re.compile(sys.argv[3] if len(sys.argv)>3 else '^agc_')
tot=0; first=0; other={}; missing={}
for f in glob.glob(B+'/**/CTestTestfile.cmake',recursive=True):
    for n,rest in re.findall(r'add_test\(\[=*\[([^\]]+)\]=*\] (.*)\)$',open(f).read(),re.M):
        if not rx.search(n): continue
        tot+=1; toks=re.findall(r'"([^"]*)"',rest)
        paths=[p for t in toks for p in re.findall(re.escape(B)+r'/[^\s;=]+',t)]
        if toks and toks[0].startswith(B+'/'): first+=1
        for p in paths:
            if not os.path.exists(p): missing.setdefault(p[len(B)+1:],[]).append(n)
            elif os.path.isfile(p) and os.path.getmtime(p)<since: other.setdefault(p[len(B)+1:],[]).append(n)
print('tests',tot,'| program is first word',first,'| other',tot-first)
for title,d in (('OLDER',other),('MISSING',missing)):
    print(title,len(d),'files,',len({n for v in d.values() for n in v}),'tests')
    for p,v in sorted(d.items(),key=lambda x:-len(x[1]))[:40]: print('  ',(__import__('time').strftime('%m-%d %H:%M',__import__('time').localtime(os.path.getmtime(B+'/'+p))) if title=='OLDER' else ''),p,len(v),v[0])
