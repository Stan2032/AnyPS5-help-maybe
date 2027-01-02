"""fpcmp.py BASE FIX : compare module fingerprints by (stage, code); order within a program kept"""
import sys,collections
def load(p):
    d=collections.defaultdict(list)
    for l in open(p):
        f=l.split()
        if len(f)==4: d[(f[0],f[1])].append((int(f[2]),f[3]))
    return d
a,b=load(sys.argv[1]),load(sys.argv[2]); same=ch=0; out=[]
for k in sorted(set(a)|set(b)):
    x,y=a.get(k,[]),b.get(k,[])
    if sorted(x)==sorted(y): same+=1
    elif not x or not y: out.append((k,'only in '+('fix' if not x else 'main'),len(x),len(y)))
    elif {h for _,h in x}=={h for _,h in y}: same+=1
    else: ch+=1; out.append((k,'changed',sorted({n for n,_ in x}),sorted({n for n,_ in y})))
print('programs: %d in main, %d with the fix; identical %d, changed %d, in one only %d'%(len(a),len(b),same,ch,len(out)-ch))
for o in out[:40]: print(' ',o[0][0],o[0][1],*o[1:])
