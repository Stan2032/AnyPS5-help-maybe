import sys,os,collections
b,c=sys.argv[1:3]; seeds=sys.argv[3:]; modes=os.environ.get('MODES','none null unmapped range rubbish float zero').split()
D='/tmp/claude-0/s/148478877255/scratchpad/wl/pr/'
def rd(v,m,s): return {tuple(l.split('|')[1:3]):l.rstrip().split('|')[3:] for l in open(f'{D}{v}_{m}_{s}.txt') if l.startswith('EACH')}
fin=lambda x:x[1] in('right','wrote') or x[1].startswith('wrote') or x[1].startswith('WRONG') or x[1].startswith('wrong')
print('%-9s %6s %6s %6s %6s %6s | %s'%('junk','runs','same','gained','LOST','changed','what was lost'))
for m in modes:
    n=same=g=l=d=0; why=collections.Counter(); ex=[]
    for s in seeds:
        A,B=rd(b,m,s),rd(c,m,s); assert A.keys()==B.keys(),(m,s,len(A),len(B))
        for k in A:
            x,y=A[k],B[k]; n+=1
            if x[1:]==y[1:]: same+=1
            elif not fin(x) and fin(y): g+=1
            elif fin(x) and not fin(y): l+=1; why[(x[0],x[1],y[1])]+=1; ex.append((s,)+k)
            else: d+=1; why[('chg',x[1],y[1])]+=1
    print('%-9s %6d %6d %6d %6d %6d | %s %s'%(m,n,same,g,l,d,dict(why),ex[:3]))
