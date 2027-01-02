import sys
sys.path[:0]=['/tmp/claude-0/s/148478877255/scratchpad/wl']
import webfuzz as w
from gen import assemble
HEAD=['s_load_dword s16, s[0:1], 0x50','s_load_dword s17, s[0:1], 0xb0','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_load_dwordx4 s[24:27], s[0:1], 0x40','s_load_dwordx4 s[28:31], s[0:1], 0xa0','s_load_dwordx8 s[8:15], s[0:1], 0x0','s_waitcnt 0']
S1='image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D'
k=0
def prog(load,twice=False,exec0=False):
    global k; k+=1; X='Lx%d'%k
    L=HEAD+['s_cmp_eq_u32 s16, 0','s_cbranch_scc1 '+X,load,'s_waitcnt 0',X+':']
    if exec0: L+=['s_mov_b32 exec_lo, 0']
    L+=[S1,'s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0']
    if twice: L+=[S1,'s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 4']
    return L+['s_endpgm']
full='s_buffer_load_dwordx8 s[8:15], s[28:31], s17'
P={'BufferTableCode':prog(full),'BufferTableTwiceCode':prog(full,True),'BufferTableHalfCode':prog('s_buffer_load_dwordx4 s[8:11], s[28:31], s17'),'BufferTableNoLaneCode':prog(full,False,True)}
def prog2(second,skip='s_cmp_eq_u32 s16, 2'):
    global k; k+=1; X,Y='Lx%d'%k,'Ly%d'%k
    return HEAD+['s_bitcmp1_b32 s16, 0','s_cbranch_scc0 '+X,full,'s_waitcnt 0',X+':','s_bitcmp1_b32 s16, 1','s_cbranch_scc0 '+Y,second,'s_waitcnt 0',Y+':',S1,'s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_endpgm']
P['BufferTableSameCode']=prog2(full)
P['BufferTableTailCode']=prog2('s_buffer_load_dwordx4 s[12:15], s[28:31], s17 offset:0x10')
codes=assemble([(32,p) for p in P.values()])
out=''
for n,c in zip(P,codes):
    ws=[int(x) for x in c]; out+='alignas(256) constexpr std::array<std::uint32_t, %d> %s{\n'%(len(ws),n)+''.join('    '+', '.join('0x%08xu'%x for x in ws[i:i+8])+',\n' for i in range(0,len(ws),8))+'};\n\n'
    print(n,len(ws),'sample pc',[hex(4*i) for i,x in enumerate(ws) if x>>16==0xf09c])
open('bt_code.txt','w').write(out)
