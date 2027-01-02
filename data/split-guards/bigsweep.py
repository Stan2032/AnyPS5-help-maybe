import os,sys
S='/tmp/claude-0/s/148478877255/scratchpad'
exec(open(S+'/pf/linered.py').read().split('body=eval')[0])
import captest as C
r=open(S+'/pf/rawpad.py').read(); i=r.index('PAD='); exec(r[:i])
CASES['9 test program']=None
lay=dict(T=0x40,D=0x20,V=0x10,M=0,P0=0x60,P1=0x68,PF=0x90)
own2=lambda L,tag:[(x[0]+tag+':') if x in('a:','b:','c:','d:','e:') else (x+tag) if x.startswith(('s_cbranch','s_branch')) else x for x in L]
pads=[120,250,500,1000,2000]; ks=sorted(CASES)[int(os.environ['SHARD'])::3]
for k in ks:
    p=[C.prog(n,**lay) if CASES[k] is None else own2(['s_mov_b32 s70, 0']*n+CASES[k],'z') for n in pads]
    print('%-44s %s'%(k,' '.join(f'{n}{"R" if x else "."}' for n,x in zip(pads,refused(p,null=0x43)))),flush=True)
