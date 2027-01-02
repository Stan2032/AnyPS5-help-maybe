import sys,glob,re,collections
for tag in sys.argv[1:]:
    C=collections.Counter(); R=collections.Counter(); a=b=0; fs=sorted(glob.glob(f'/tmp/claude-0/s/148478877255/scratchpad/wl/m_{tag}_*.txt')); odd=[]
    for f in fs:
        for l in open(f):
            m=re.match(r' *(\d+)  (whole|mixed|junk|null used|not run) +(.*?)\s*$',l)
            if m: C[(m[2],m[3])]+=int(m[1])
            m=re.match(r'   refusal +(\d+) (.*)',l)
            if m: R[m[2]]+=int(m[1])
            m=re.match(r'   programs refused (\d+) of (\d+)',l)
            if m: a+=int(m[1]); b+=int(m[2])
            if l.startswith('!!') or l.startswith('exit') or 'Traceback' in l: odd.append(f.split('/')[-1]+' '+l[:260])
    print(f'== {tag}: {len(fs)} seeds, {sum(C.values())} runs, programs refused {a} of {b}')
    for k in ('whole','mixed','junk','null used','not run'): 
        if any(x==k for x,_ in C): print('  %-10s'%k,', '.join(f'{v} {r}' for (x,r),v in sorted(C.items()) if x==k))
    for k,v in R.most_common(6): print('   refusal',v,k)
    for o in odd[:6]: print('  ',o.rstrip())
