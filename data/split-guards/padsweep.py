import os,sys
S='/tmp/claude-0/s/148478877255/scratchpad'
src=open(S+'/pf/linered.py').read().split('body=eval')[0]; exec(src)
import importlib.util
r=open(S+'/pf/rawpad.py').read(); i=r.index('PAD='); sys.argv=['x',B,I,LD]; exec(r[:i])
def own2(L,tag): return [(x[0]+tag+':') if x in('a:','b:','c:','d:','e:') else (x+tag) if x.startswith(('s_cbranch','s_branch')) else x for x in L]
shard=int(os.environ['SHARD']); pads=list(range(0,64,1))
for k in sorted(CASES)[shard::3]:
    out=''
    progs=[own2(['s_mov_b32 s70, 0']*n+CASES[k],'z') for n in pads]
    for s in range(0,len(progs),16): out+=''.join('R' if x else '.' for x in refused(progs[s:s+16],null=0x43))
    print('%-44s %s'%(k,out),flush=True)
