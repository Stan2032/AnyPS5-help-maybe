"""which step, among those that ran, goes with a wrong fault: usage who.py LOG SEED COUNT (same env as the run)"""
import sys,re,collections,os
sys.path[:0]=['/tmp/claude-0/s/148478877255/scratchpad/wl']; import webfuzz as w
seed,count=int(sys.argv[2]),int(sys.argv[3]); C=collections.Counter()
res={}
for l in open(sys.argv[1]):
    if l.startswith('EACH'): _,i,k,kind,r,_w=l.strip().split('|'); res[int(i),int(k)]=(kind,r)
def flow(body,sel,last):
    for n in body:
        t=n[0]
        if t in 'LSBV' and t!='LOOP':
            T='T' if (t=='L' or (t in 'BV' and n[1]<5)) else 'S'
            for d in range(n[2],n[2]+n[3]): last[T,d]=(t if t!='L' or n[1]!='d' else 'direct', n in first)
        elif t=='IF': flow(n[2] if sel[2+n[1]//32]>>(n[1]%32)&1 else n[3],sel,last)
        elif t=='LOOP':
            for _ in range(n[1]): flow(n[2],sel,last)
for i in range(count):
    b,l,runs=w.build(seed,i); first=[n for n in b if n[0] in ('L','S','B','V')]
    for k,(sel,nulls,used,out,kind) in enumerate(runs):
        r=res.get((i,k))
        if not r or r[0].strip()!='whole': continue
        last={}; flow(b,sel,last); key=tuple(sorted({(a[0],v[0],'always' if v[1] else 'conditional') for a,v in last.items()}))
        for x in key: C[x,r[1].strip()]+=1
for k,v in sorted(C.items()): print(v,k)
