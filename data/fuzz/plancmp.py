import collections,sys
d=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    n,rest=l.split(' ',1); i,k,s=n.split(':'); d[(int(i),k)][s]=rest.strip()
short=lambda x: 'refused: '+x[8:70] if x.startswith('refused') else x
c=collections.Counter(); diff=[]
for k,v in d.items():
    c[(k[1],short(v['cs']))]+=1
    for s in ('ps','wqm','smp'):
        if v.get(s)!=v['cs']: diff.append((k,s,v['cs'][:80],(v.get(s) or 'missing')[:80]))
for k,n in sorted(c.items()): print(n,k)
print('programs',len(d),'differences from compute:',collections.Counter((x[1],'cs '+short(x[2])[:40],'-> '+short(x[3])[:40]) for x in diff))
