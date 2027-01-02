import sys
sys.path[:0]=['/tmp/claude-0/s/148478877255/scratchpad/wl']
import webfuzz as w
from gen import assemble
HEAD=['s_load_dwordx4 s[4:7], s[0:1], 0x0','s_load_dwordx4 s[8:11], s[0:1], 0x10','s_load_dwordx4 s[12:15], s[0:1], 0x20','s_waitcnt 0','v_mov_b32_e32 v8, 0','v_mov_b32_e32 v9, 0']
KEY=lambda s,o:['buffer_load_dword v10, off, s[12:15], 0%s'%(' offset:%d'%o if o else ''),'s_waitcnt 0','v_readfirstlane_b32 s%d, v10'%s]
LOAD=['s_buffer_load_dwordx8 s[20:27], s[4:7], s16','s_waitcnt 0','image_load v[0:3], v[8:9], s[20:27] dmask:0xf dim:SQ_RSRC_IMG_2D unorm','s_waitcnt 0']
END=['buffer_store_dword v0, off, s[8:11], 0','s_endpgm']
P={
'SumCode':HEAD+KEY(16,0)+['s_lshl_b32 s16, s16, 5','s_add_u32 s16, s16, 0x20']+LOAD+END,
'JoinCode':HEAD+KEY(16,0)+KEY(17,4)+KEY(18,8)+['s_lshl_b32 s16, s16, 5','s_cmp_eq_u32 s18, 0','s_cbranch_scc1 j','s_lshl_b32 s16, s17, 5','j:']+LOAD+END,
'LoopCode':HEAD+['s_mov_b32 s16, 0','l:']+LOAD+['s_lshr_b32 s17, s16, 3','buffer_store_dword v0, off, s[8:11], s17','s_add_u32 s16, s16, 32','s_cmp_lg_u32 s16, 0x80','s_cbranch_scc1 l','s_endpgm'],
'UnscaledCode':HEAD+KEY(16,0)+KEY(18,8)+['s_cmp_eq_u32 s18, 0','s_cbranch_scc1 u','s_mov_b32 s16, 0x40','u:']+LOAD+END,
}
P={
'SubtractCode':HEAD+KEY(16,0)+['s_lshl_b32 s16, s16, 5','s_add_u32 s16, s16, 0xffffffe0']+LOAD+END,
'TwoLoadsCode':HEAD+['buffer_load_dword v10, off, s[12:15], 0 glc','buffer_load_dword v11, off, s[12:15], 0 offset:4 glc','s_waitcnt 0','buffer_store_dword v11, off, s[12:15], 0 glc','s_waitcnt 0','s_waitcnt_vscnt null, 0','buffer_load_dword v12, off, s[12:15], 0 glc','s_waitcnt 0','v_lshlrev_b32_e32 v10, 5, v10','v_lshlrev_b32_e32 v12, 5, v12','v_add_nc_u32_e32 v10, v10, v12','v_readfirstlane_b32 s16, v10']+LOAD+END,
'PointerCode':HEAD+KEY(16,0)+KEY(17,4)+KEY(18,8)+['s_and_b32 s5, s5, 0xffff','s_lshl_b32 s16, s16, 5','s_cmp_eq_u32 s18, 0','s_cbranch_scc1 p','s_lshl_b32 s16, s17, 5','p:','s_add_u32 s16, s16, 32','s_load_dwordx8 s[20:27], s[4:5], s16']+LOAD[1:]+END,
'CarryCode':HEAD+KEY(16,0)+['s_lshl_b32 s16, s16, 5','s_add_u32 s17, s16, 0xffffffe0','s_addc_u32 s16, s16, 0']+LOAD+END,
}
names=list(P); codes=assemble([(32,P[n]) for n in names])
for n,c in zip(names,codes):
    c=list(c); print('alignas(256) constexpr std::array<std::uint32_t, %d> %s{'%(len(c),n))
    for i in range(0,len(c),8): print('    '+', '.join('0x%08xu'%x for x in c[i:i+8])+',')
    print('};\n')
