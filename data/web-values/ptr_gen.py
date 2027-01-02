import sys; sys.path.insert(0,'/tmp/claude-0/s/148478877255/scratchpad/fz')
from gen import assemble
head=['s_load_dword s16, s[0:1], 0x50','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_load_dwordx4 s[24:27], s[0:1], 0x40','s_load_dwordx4 s[4:7], s[0:1], 0xa0','s_load_dwordx2 s[2:3], s[0:1], 0xb0','s_waitcnt 0']
tail=['s_waitcnt 0','image_sample_lz v[0:3], v[0:1], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_endpgm']
two=head+['s_cmp_eq_u32 s16, 0','s_cbranch_scc1 first','s_load_dwordx8 s[8:15], s[6:7], 0','s_branch join','first:','s_load_dwordx8 s[8:15], s[4:5], 0','join:']+tail
three=head+['s_cmp_eq_u32 s16, 0','s_cbranch_scc1 first','s_cmp_eq_u32 s16, 2','s_cbranch_scc1 second','s_load_dwordx8 s[8:15], s[2:3], 0','s_branch inner','second:','s_load_dwordx8 s[8:15], s[6:7], 0','inner:','s_mov_b32 s17, 0','s_branch join','first:','s_load_dwordx8 s[8:15], s[4:5], 0','join:']+tail
for name,p in (('two',two),('three',three)):
    words=assemble([(32,p)])[0]
    print(name,len(words),' '.join('%08x'%w for w in words))
    for i,w in enumerate(words):
        if w>>26==0x3d: print('   smem at 0x%x %08x %08x'%(i*4,w,words[i+1]))
