import sys,io,contextlib; sys.path.insert(0,'/tmp/claude-0/s/148478877255/scratchpad/fz'); sys.path.insert(0,'/tmp/claude-0/s/148478877255/scratchpad/wv')
from gen import assemble
with contextlib.redirect_stdout(io.StringIO()): import ptr_gen
head=ptr_gen.head; body=ptr_gen.tail[:-1]
reload_=head+['s_load_dwordx8 s[8:15], s[4:5], 0','s_cmp_eq_u32 s16, 3','s_cbranch_scc0 once','s_load_dwordx8 s[8:15], s[4:5], 0','once:','s_cmp_eq_u32 s16, 2','s_cbranch_scc0 keep','s_load_dwordx8 s[8:15], s[6:7], 0','keep:','s_cmp_eq_u32 s16, 0','s_cbranch_scc1 done']+body+['done:','s_endpgm']
if __name__=='__main__':
    w=assemble([(32,reload_)])[0]; print(len(w),[hex(i*4) for i,x in enumerate(w) if x>>26==0x3d])
