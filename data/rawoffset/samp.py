"""two branches load the same S# at a register offset; does the sampler survive? samp.py LIBDIR..."""
import re
S='/tmp/claude-0/s/148478877255/scratchpad'
s=open(S+'/wl/raw4.py').read()
i=s.index("P=[("); j=s.index("codes=assemble(")
new='''
X=['image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_waitcnt 0','s_endpgm']
def sb(loads,n):
    L=['s_and_b32 s73, s73, 0xffff','s_load_dwordx8 s[8:15], s[40:41], 0x0','s_waitcnt 0']
    for i,(bit,off) in enumerate(loads): L+=['s_bitcmp1_b32 s30, %d'%bit,'s_cbranch_scc0 Ls%d_%d'%(n,i),'s_load_dwordx4 s[20:23], s[72:73], '+off,'s_waitcnt 0','Ls%d_%d:'%(n,i)]
    return L+X
R='s2 offset:0x80'
P=[('S# one branch',sb([(0,R)],1)),('same S# on two branches',sb([(0,R),(1,R)],2)),('same S#, fixed offset',sb([(0,'0xc0'),(1,'0xc0')],3)),('two S# on two branches',sb([(0,R),(1,'s2 offset:0xa0')],4))]
'''
h=s[s.index('HEAD=w.HEAD'):]; h=h[:h.index(chr(10))+1]; s=s[:i]+new+h+s[j:]
s=s.replace("HEAD+(body(l) if isinstance(l[0],tuple) else l)","HEAD+l").replace("sels=list(range(8))","sels=list(range(4))")
open(S+'/wl/samp_gen.py','w').write(s)
