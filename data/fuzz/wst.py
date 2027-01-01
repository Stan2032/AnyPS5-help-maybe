import sys,json; from wf import *
binary,seed,count,icd,wave,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),sys.argv[6]
r=random.Random(seed); inp=inputs(r); P=[]
while len(P)<count:
    try: P.append(W(r,inp,wave,{}))
    except AssertionError: pass
R=batch(binary,inp,P,icd,f'wst{os.getpid()}')
json.dump([[a,b,p.sh,bool([l for l in p.a if 'v_mul_u32_u24' in l])] for (a,b),p in zip(R,P)],open(out,'w'))
