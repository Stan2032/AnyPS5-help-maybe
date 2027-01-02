"""sum.py TAG...: add up the per-seed tables of many.sh runs"""
import sys,glob,re,collections
S='/tmp/claude-0/s/148478877255/scratchpad/pf/'
for tag in sys.argv[1:]:
    C=collections.Counter(); R=collections.Counter(); bad=0; fs=sorted(glob.glob(S+f'm_{tag}_*.txt'))
    for f in fs:
        for l in open(f):
            m=re.match(r' *(\d+)  (mapped|no null at all|null run, unused|null used|not run|missed fault.*?) *(right|refused|fault, but wrote|fault|nothing stored|WRONG|device error)?\s*$',l)
            if m: C[(m[2],m[3] or '')]+=int(m[1])
            m=re.match(r'   refusal +(\d+) (.*)',l)
            if m: R[re.sub(r'\d+|0x[0-9a-f]+','N',m[2])[:90]]+=int(m[1])
    print(f'== {tag}: {len(fs)} seeds, {sum(C.values())} runs'); 
    for k in ('no null at all','mapped','null run, unused','null used'): print('  %-17s'%k,', '.join(f'{v} {r}' for (a,r),v in sorted(C.items()) if a==k))
    o={k:v for k,v in C.items() if k[0] not in ('no null at all','mapped','null run, unused','null used')}; print('  other',o or 'none','| refusals',dict(R))
