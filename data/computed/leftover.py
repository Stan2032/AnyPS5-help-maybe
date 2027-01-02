"""Every run with complete descriptors that the Computed build (argv[1]) still stops or refuses: what did it sample?"""
import sys,os,subprocess,json,collections
lib=sys.argv[1]; mode=os.environ.get('M','none')
groups={'1,5':[(41,40),(42,40),(44,40)],'4,18':[(45,40),(46,40)],'':[(47,30),(48,30)]}
if len(sys.argv)>2:
    import webfuzz as w
    seed,n=int(sys.argv[2]),int(sys.argv[3]); R=[l.rstrip().split('|')[1:] for l in open(f'pr/{lib}_{mode}_{seed}.txt') if l.startswith('EACH')]; C=collections.Counter()
    P={}
    for i,k,kind,res,_ in R:
        i,k=int(i),int(k)
        if i not in P: P[i]=w.build(seed,i)
        body,lines,runs=P[i]; sel=runs[k][0]
        assert runs[k][4].replace(' ','_')==kind or kind=='null_used',(seed,i,k,runs[k][4],kind)
        if kind!='whole' or res=='right': continue
        if res=='refused': C['refused']+=1; continue
        T=[('first',)]*8; Q=[('first',)]*4; ex=set(); c=[0]
        def go(b):
            for s in b:
                t=s[0]
                if t in 'LSBV' and t!='LOOP':
                    c[0]+=1; a,m=s[2],s[3]; d=T if (t=='L' or t in 'BV' and s[1]<5) else Q; d[a:a+m]=[(t,c[0],m)]*m
                elif t=='J': (T if s[1]<20 else Q)[s[1]-(8 if s[1]<20 else 20)]=('J',)
                elif t=='IF': go(s[2] if sel[2+s[1]//32]>>(s[1]%32)&1 else s[3])
                elif t=='LOOP':
                    for _ in range(s[1]): go(s[2])
                elif t=='X':
                    if any(x[0]=='V' for x in Q): ex.add('S# from a computed offset')
                    if any(x[0]=='V' for x in T) and len({x[1:2] for x in T})>1: ex.add('T# put together from several loads, one at a computed offset')
        go(body); C[' + '.join(sorted(ex)) or 'UNEXPLAINED %d/%d'%(i,k)]+=1
    print(json.dumps(C)); sys.exit()
tot=collections.Counter()
for st,l in groups.items():
    for s,n in l:
        e=dict(os.environ,TABLES='1'); 
        if st: e['STEPS']=st
        else: e['STEPS']=os.environ.get('S32','1,5')
        p=subprocess.run([sys.executable,__file__,lib,str(s),str(n)],env=e,capture_output=True,text=True)
        if p.returncode: print(s,p.stderr[-300:]); continue
        tot.update(json.loads(p.stdout))
for k,v in tot.most_common(): print('%5d %s'%(v,k))
