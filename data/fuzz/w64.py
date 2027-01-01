import sys,itertools; import wf; from wf import *
binary,icd=sys.argv[1],sys.argv[2]; r=random.Random(5); inp=inputs(r); P=[]; K=[]
for sel,cmp_,upd in itertools.product(['rfl','ff1'],['x32','v32','x64','v64'],['xor','andn2rem','andn2ex']):
    f={"kind":"image","src":"vload","inner":"plain","count":1,"wrap":"none","drop":0,"order":"order","sel":sel,"cmp":cmp_,"upd":upd}
    p=W(r,inp,64,f); P.append(p); K.append((sel,cmp_,upd))
R=batch(binary,inp,P,icd,f'w64{os.getpid()}')
for k,x in zip(K,R): print(*k,x[0],(x[1][:60] if x[0]!='refused' else ''))
print(collections.Counter(x[0] for x in R)); m=[x[1] for x in R if x[0]=='refused']; print(m[0][:900] if m else '')
