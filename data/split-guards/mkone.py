import sys,struct
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path.insert(0,S+'/pf')
import ptrfuzz as P
seed,i,run,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
b,l,runs=P.build(seed,i); c=P.assemble([(32,l)])[0]; sel,n,*_=runs[run]
open(out,'wb').write(struct.pack('<II',1,len(c))+c.tobytes()+struct.pack('<I',1)+struct.pack('<5I',*sel,n)); print('sel',sel,'nulls',bin(n))
