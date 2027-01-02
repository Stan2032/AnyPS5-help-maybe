import sys,io,contextlib; sys.path.insert(0,'/tmp/claude-0/s/148478877255/scratchpad/fz'); sys.path.insert(0,'/tmp/claude-0/s/148478877255/scratchpad/wv')
from gen import assemble
with contextlib.redirect_stdout(io.StringIO()): import ptr_gen
tail=ptr_gen.tail
def side(ptr): return ['s_load_dword s28, %s, 0x1c'%ptr,'s_waitcnt 0','v_mov_b32 v5, s28']
lane=['s_load_dword s16, s[0:1], 0x50','s_load_dwordx8 s[8:15], s[0:1], 0','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_load_dwordx4 s[24:27], s[0:1], 0x40','s_load_dwordx4 s[4:7], s[0:1], 0xa0','s_waitcnt 0',
 'v_cmpx_ne_u32 0, v0','s_cmp_eq_u32 s16, 0','s_cbranch_scc1 first']+side('s[6:7]')+['s_branch join','first:']+side('s[4:5]')+['join:','v_lshlrev_b32 v6, 8, v5','v_or_b32 v6, s21, v6','v_readfirstlane_b32 s21, v6']+tail
def regs(ptr): return ['s_load_dwordx8 s[8:15], %s, 0'%ptr,'s_waitcnt 0']+['v_mov_b32 v%d, s%d'%(10+i,8+i) for i in range(8)]
water=['s_load_dword s16, s[0:1], 0x50','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_load_dwordx4 s[24:27], s[0:1], 0x40','s_load_dwordx4 s[4:7], s[0:1], 0xa0','s_waitcnt 0',
 'v_cmp_eq_u32 vcc_lo, 0, v0','s_cmp_eq_u32 s16, 0','s_cselect_b32 vcc_lo, -1, 0','s_and_saveexec_b32 s17, vcc_lo','s_cbranch_execz skipa']+regs('s[4:5]')+['skipa:','s_xor_b32 exec_lo, exec_lo, s17','s_cbranch_execz skipb']+regs('s[6:7]')+['skipb:','s_mov_b32 exec_lo, s17','again:']+['v_readfirstlane_b32 s%d, v%d'%(8+i,10+i) for i in range(8)]+[
 'v_cmp_eq_u32 vcc_lo, s8, v10']+sum([['v_cmp_eq_u32 s18, s%d, v%d'%(8+i,10+i),'s_and_b32 vcc_lo, vcc_lo, s18'] for i in range(1,8)],[])+['s_and_saveexec_b32 s18, vcc_lo','image_sample_lz v[20:23], v[0:1], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','s_xor_b32 exec_lo, exec_lo, s18','s_cbranch_execnz again','s_mov_b32 exec_lo, s17','buffer_store_dword v20, off, s[24:27], 0','s_endpgm']
if __name__=='__main__':
    for name,p in (('lane',lane),('water',water)):
        w=assemble([(32,p)])[0]; print(name,len(w),' '.join('%08x'%x for x in w))
        for i,x in enumerate(w):
            if x>>26==0x3d: print('   smem at 0x%x %08x'%(i*4,x))
