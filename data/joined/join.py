import sys,collections
v=sys.argv[1]
def rd(f): return {tuple(l.split('|')[1:3]):l.rstrip().split('|')[3:] for l in open(f) if l.startswith('EACH')}
good=lambda r:r=='right' or r.startswith('wrote')
for name,seeds,old in (('A Evergate',(11,12,13,14,15),'each_web3_%d.txt'),('B Computed',(41,42,44,45,46),'pr/ct5_none_%d.txt'),('C Branches+Pointers',(61,62,63,64,65),'pr/rp1_none_%d.txt')):
    O,N={},{}
    for s in seeds:
        a,b=rd(old%s),rd('jn/%s_%s_%d.txt'%(v,name[0],s)); assert a.keys()==b.keys(),(name,s,len(a),len(b)); O.update({(s,)+k:x for k,x in a.items()}); N.update({(s,)+k:x for k,x in b.items()})
    print(name,len(O),'runs')
    for kind in ('whole','mixed','null_used','junk'):
        K=[k for k in O if O[k][0]==kind]
        if K: print('  %-10s %5d | alone %s | joined %s'%(kind,len(K),dict(collections.Counter(O[k][1] for k in K)),dict(collections.Counter(N[k][1] for k in K))))
    lost=[k for k in O if good(O[k][1]) and not good(N[k][1])]; ref=[k for k in O if O[k][1]!='refused' and N[k][1]=='refused']
    print('   right alone, not right joined:',len(lost),lost[:6],'| newly refused',len(ref),sorted({k[:2] for k in ref})[:6],'| WRONG',sum(x[1].startswith('WRONG') for x in N.values()),'| other value',sum(good(O[k][1]) and good(N[k][1]) and O[k][2]!=N[k][2] for k in O))
