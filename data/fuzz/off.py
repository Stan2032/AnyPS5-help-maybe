import sys,subprocess; from wf import *
seed,idx,at=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3],16); r=random.Random(seed); inp=inputs(r); P=[]
while len(P)<=idx:
    try: P.append(W(r,inp,32,{}))
    except AssertionError: pass
t='\n'.join(P[idx].text()); q=subprocess.run(['llvm-mc-20','-triple=amdgcn','-mcpu=gfx1013','-mattr=+wavefrontsize32,-wavefrontsize64','-show-encoding'],input=t.encode(),capture_output=True).stdout.decode(); o=0
for l in q.split('\n'):
    m=re.search(r'encoding: \[(.*?)\]',l)
    if not m: continue
    n=len(m[1].split(','))
    if abs(o-at)<=16: print(hex(o),l.split(';')[0].strip()[:90], '<==' if o==at else '')
    o+=n
