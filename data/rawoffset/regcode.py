import sys,os
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path[:0]=[S+'/wl']
import webfuzz as w
from gen import assemble
HEAD=['s_load_dword s16, s[0:1], 0x50','s_load_dwordx8 s[8:15], s[0:1], 0x0','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_load_dwordx4 s[24:27], s[0:1], 0x40','s_waitcnt 0']
END=['v_mov_b32_e32 v10, 0x3fc00000','v_mov_b32_e32 v11, 0','image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_endpgm']
k=0
def prog(*loads):
    global k; L=list(HEAD)
    for bit,l in enumerate(loads): k+=1; L+=['s_bitcmp1_b32 s16, %d'%bit,'s_cbranch_scc0 Lx%d'%k,l,'s_waitcnt 0','Lx%d:'%k]
    return L+END
T=lambda s:'s_load_dwordx8 s[8:15], s[0:1], s%d'%s
Q=lambda s:'s_load_dwordx4 s[20:23], s[0:1], s%d'%s
P={'RegisterSameCode':prog(T(2),T(2)),'RegisterTwoCode':prog(T(2),T(3)),'RegisterSamplerCode':prog(Q(3),Q(3))}
codes=assemble([(32,p) for p in P.values()]); out=''; pcs=set()
for n,c in zip(P,codes):
    ws=[int(x) for x in c]; out+='alignas(256) constexpr std::array<std::uint32_t, %d> %s{\n'%(len(ws),n)+''.join('    '+', '.join('0x%08xu'%x for x in ws[i:i+8])+',\n' for i in range(0,len(ws),8))+'};\n\n'
    pcs|={4*i for i,x in enumerate(ws) if x>>16==0xf09c}; print(n,len(ws),[hex(p) for p in pcs])
open(S+'/wl/reg_code.txt','w').write(out); print('PC',[hex(p) for p in pcs])
