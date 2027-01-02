import sys
ms=['none','null','unmapped','range','rubbish','float','random','dangling','zero']; a,b=sys.argv[1:3]
def rd(n,m):
    d={}
    for l in open(f'/tmp/claude-0/s/148478877255/scratchpad/wl/junk_{n}_{m}.txt').read().split('\n')[1:]:
        if l.strip(): d[l[:32].strip()]=[x.strip().split(' ')[0] for x in l[32:].split(' | ')]
    return d
ab={'right':'R','nothing':'-','WRONG':'0','refused':'X'}
print('%-32s'%(a+' / '+b),' '.join('%-9s'%m for m in ms))
for n in rd(a,'none'): print('%-32s'%n,' '.join('%-9s'%('/'.join(''.join(ab.get(x,'?') for x in rd(w,m).get(n,['?'])) for w in (a,b))) for m in ms))
