from hand import check
z = ['v_mov_b32 v50, 0']
loop = ['L1:', 'v_add_nc_u32 v50, 1, v50', 's_add_u32 s24, s24, 1', 's_cmp_lt_u32 s24, 2', 's_cbranch_scc1 L1']
check({
 'loop from exec': z + ['s_mov_b32 s24, exec_lo'] + loop,
 'loop from -1': z + ['s_mov_b32 s24, -1'] + loop,
 'loop from 0': z + ['s_mov_b32 s24, 0'] + loop,
 'exec + 1': z + ['s_mov_b32 s24, exec_lo', 's_add_u32 s24, s24, 1', 'v_mov_b32 v50, s24'],
 'exec + 2': z + ['s_mov_b32 s24, exec_lo', 's_add_u32 s24, s24, 2', 'v_mov_b32 v50, s24'],
 'exec': z + ['s_mov_b32 s24, exec_lo', 'v_mov_b32 v50, s24'],
 'exec < 2': z + ['s_mov_b32 s24, exec_lo', 's_cmp_lt_u32 s24, 2', 's_cbranch_scc1 L9', 'v_mov_b32 v50, 7', 'L9:'],
 'loop from exec, no step 1st': z + ['s_mov_b32 s24, exec_lo', 'L1:', 'v_add_nc_u32 v50, 1, v50', 'v_add_nc_u32 v50, 4, v50', 's_add_u32 s24, s24, 1', 's_cmp_lt_u32 s24, 3', 's_cbranch_scc1 L1'],
})
