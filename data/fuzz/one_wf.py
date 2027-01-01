import sys,json; from wf import *
import subprocess
binary,seed,idx,icd=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
r=random.Random(seed); inp=inputs(r); P=[]
while len(P)<=idx:
    try: P.append(W(r,inp,32,{}))
    except AssertionError: pass
p=P[idx]; tx=[(32,[re.sub(r'\bL(\d+)\b',r'P0_\1',l) for l in p.text()])]
for k in range(3):
    res,pr=run(binary,inp,tx,f'o{os.getpid()}',env(icd)); g=res[0][2][:32,0] if res and not res[0][0] else None
    print(res[0][0],res[0][1][:100],None if g is None else (hex(int(g[0])),int((g==(p.v[p.acc]&M)).sum())),[l[:230] for l in pr.stderr.decode(errors='replace').split('\n') if 'BDA' in l or 'fault' in l.lower() or 'table' in l][:4])
if '-p' in sys.argv: print('\n'.join(p.a))
