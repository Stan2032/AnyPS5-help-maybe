"""the natural program for the permanent capture test, in the test's own table layout: T# 0, output V# 0x40, modes 0x50, pointers 0x60 T, 0x68 T, 0x70 S, 0x78 S"""
import sys
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path.insert(0,S+'/pf'); sys.path.insert(0,S+'/fz')
def prog(T=0,V=0x40,M=0x50,P0=0x60,P1=0x68,PF=0x70,PD=0x78):
    return f'''s_load_dwordx4 s[28:31], s[0:1], {M:#x}
s_load_dwordx8 s[8:15], s[0:1], {T:#x}
s_load_dwordx4 s[24:27], s[0:1], {V:#x}
s_load_dwordx2 s[2:3], s[0:1], {PD:#x}
s_waitcnt 0
s_load_dwordx4 s[20:23], s[2:3], 0
s_cmp_eq_u32 s28, 0
s_cbranch_scc1 sample
s_load_dwordx2 s[2:3], s[0:1], {PF:#x}
s_waitcnt 0
s_load_dwordx4 s[20:23], s[2:3], 0
s_cmp_eq_u32 s29, 0
s_cbranch_scc1 other
s_load_dwordx2 s[2:3], s[0:1], {P1:#x}
s_waitcnt 0
s_load_dwordx8 s[8:15], s[2:3], 0
s_branch both
other:
v_cmp_gt_u32_e32 vcc_lo, s30, v0
s_cbranch_vccnz done
both:
s_load_dwordx2 s[2:3], s[0:1], {P0:#x}
s_waitcnt 0
s_load_dwordx8 s[8:15], s[2:3], 0
sample:
s_waitcnt 0
v_mov_b32_e32 v10, 0
v_mov_b32_e32 v11, 0
image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D
s_waitcnt 0
buffer_store_dword v0, off, s[24:27], 0
done:
s_endpgm'''.split('\n')
if __name__=='__main__':
    import ptrfuzz as P
    words=P.assemble([(32,prog())])[0]
    print(len(words)); print('{'+', '.join('0x%08xu'%w for w in words)+'}')
