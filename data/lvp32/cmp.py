import re,sys
D='/tmp/claude-0/s/148478877255/scratchpad/l32/'
def load(f):
    res={};out={};name={}
    for l in open(D+f+'.log',errors='replace'):
        m=re.match(r'\s*Start\s+(\d+): (\S+)',l)
        if m: name[m[1]]=m[2]; continue
        m=re.match(r'(\d+): (.*)',l)
        if m: out.setdefault(name.get(m[1],m[1]),[]).append(m[2]); continue
        m=re.match(r'\s*\d+/\d+ Test\s+#\d+: (\S+) \.*(.*)',l)
        if m: res[m[1]]='pass' if 'Passed' in m[2] else 'skip' if 'Skipped' in m[2] else 'FAIL'
    return res,out
a,ao=load(sys.argv[1]); b,bo=load(sys.argv[2]); pat=re.compile(r'skipped|SKIP',re.I)
for t in sorted(a):
    sa={re.sub(r'\d+','N',x) for x in ao.get(t,[]) if pat.search(x)}; sb={re.sub(r'\d+','N',x) for x in bo.get(t,[]) if pat.search(x)}
    if a[t]!=b.get(t) or sa!=sb:
        print(t,'|',sys.argv[1],a[t],'|',sys.argv[2],b.get(t)); 
        for x in sorted(sb-sa): print('    now runs:',x[:150])
        for x in sorted(sa-sb): print('    only skipped here:',x[:150])
print('whole-test skips in',sys.argv[1]); [print('  ',t,'|',([x for x in ao.get(t,[]) if pat.search(x)] or [''])[-1][:130]) for t in sorted(a) if a[t]=='skip']
