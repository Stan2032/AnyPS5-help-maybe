import sys,collections; seeds=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'.')
import tabfuzz as t
def small(b):
    for n in b:
        if n[0]=='AI' and n[2]%32: return True
        if n[0]=='IF' and (small(n[2]) or small(n[3])): return True
        if n[0]=='LOOP' and small(n[2]): return True
    return False
C=collections.Counter(); ex=[]
for s in seeds:
    d=collections.defaultdict(list)
    for l in open('tfr_so3_%s.txt'%s):
        if l.startswith('EACH'): _,i,sel,f,r=l.strip().split('|'); d[int(i)].append(r)
    for i,r in d.items():
        b,form,_,_=t.build(int(s),i); k='small step somewhere' if small(b) else 'all steps of 32'; C[(k,'refused' if 'refused' in r else 'right' if set(r)=={'right'} else '/'.join(sorted(set(r))))]+=1
        if k!='small step somewhere' and 'refused' in r: ex.append((s,i,form,b))
for k,v in sorted(C.items()): print('%5d programs: %-22s %s'%(v,*k))
for e in ex[:6]: print(*e)
def nested(b):
    """can some path pass a value through two vector adds (each ends in v_readfirstlane)?"""
    def walk(b,st):
        for n in b:
            k=n[0]
            if k in 'LK': st=dict(st); st[n[1]]=0
            elif k in('AI','AR'):
                v=max(st[n[1]],st[n[2]] if k=='AR' else 0); st=dict(st); st[n[1]]=min(9,v+(n[3] in 'nc'))
                worst[0]=max(worst[0],st[n[1]])
            elif k=='CS': st=dict(st); st[n[2]]=max(st[n[2]],st[n[3]])
            elif k=='IF': a,c=walk(n[2],st),walk(n[3],st); st={r:max(a[r],c[r]) for r in st}
            elif k=='LOOP':
                for _ in range(3): a=walk(n[2],st); st={r:max(a[r],st[r]) for r in st}
        return st
    worst=[0]; walk(b,{84:0,85:0,86:0}); return worst[0]>=2
D=collections.Counter(); odd=[]
for s in seeds:
    d=collections.defaultdict(list)
    for l in open('tfr_so3_%s.txt'%s):
        if l.startswith('EACH'): _,i,sel,f,r=l.strip().split('|'); d[int(i)].append(r)
    for i,r in d.items():
        b=t.build(int(s),i)[0]; why='small step' if small(b) else 'two vector adds in a row' if nested(b) else 'neither'; D[(why,'refused' if 'refused' in r else 'right')]+=1
        if why=='neither' and 'refused' in r: odd.append((s,i,b))
print(); [print('%5d %-26s %s'%(v,*k)) for k,v in sorted(D.items())]; [print('ODD',*o) for o in odd[:5]]
