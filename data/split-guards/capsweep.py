import os,sys
S='/tmp/claude-0/s/148478877255/scratchpad'
exec(open(S+'/pf/linered.py').read().split('body=eval')[0])
import captest as C
lay=dict(T=0x40,D=0x20,V=0x10,M=0,P0=0x60,P1=0x68,PF=0x90)
k=int(os.environ['SHARD']); pads=list(range(0,240,3))[k::3]; r={}
for s in range(0,len(pads),14):
    for n,x in zip(pads[s:s+14],refused([C.prog(n,**lay) for n in pads[s:s+14]],null=0x43)): r[n]=x
print(' '.join(f'{n}{"R" if r[n] else "."}' for n in pads))
