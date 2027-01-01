import json,collections,sys
A,B,seeds=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
c=collections.Counter(); ex=collections.defaultdict(list)
for s in seeds:
    a,b=[json.load(open(f'st_{l}_{s}.json')) for l in (A,B)]
    for i,(x,y) in enumerate(zip(a,b)):
        k=(x[0],y[0]); c[k]+=1
        if x[0]!=y[0] or y[0]!='ok': ex[k].append((s,i,y[2],y[3],y[1][:120]))
for k,v in c.most_common(): print(A,k[0],'->',B,k[1],v)
for k in ex:
    if 'wrong' in k or 'fault' in k or k==('ok','refused'):
        print(k); [print('  ',e[0],e[1],{q:e[2].get(q) for q in ('kind','src','inner','wrap','upd','count','drop','cmp','sel')},e[4]) for e in ex[k][:8]]
e_=ex[('refused','refused')]; d=collections.Counter((q,str(e[2].get(q))) for e in e_ for q in ('kind','src','inner','wrap','upd')); print('refused by both:',d.most_common(18)); print('  with a mul in place:',sum(e[3] for e in e_),'of',len(e_))
