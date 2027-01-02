import sys; sys.path.insert(0,'/tmp/claude-0/s/148478877255/scratchpad/fz')
from gen import assemble
p=['s_mov_b32 m0, 0','s_load_dword s16, s[0:1], 0x50','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_load_dwordx4 s[4:7], s[0:1], 0xa0','s_waitcnt 0','v_mov_b32 v0, 0.5','v_mov_b32 v1, 0',
 's_cmp_eq_u32 s16, 0','s_cbranch_scc1 first','s_load_dwordx8 s[8:15], s[6:7], 0','s_branch join','first:','s_load_dwordx8 s[8:15], s[4:5], 0','join:','s_waitcnt 0',
 'image_sample_lz v[0:3], v[0:1], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','exp mrt0 v0, v1, v2, v3 done vm','s_endpgm']
w=assemble([(64,p)])[0]
for i,x in enumerate(w):
    if x>>26==0x3d: sys.stderr.write('   smem at 0x%x %08x\n'%(i*4,x))
print(', '.join('0x%08xu'%x for x in w)); print(len(w),file=sys.stderr)
