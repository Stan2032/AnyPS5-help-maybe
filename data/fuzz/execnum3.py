import sys; icd = sys.argv[1]; import hand; from hand import check, S
z = ['v_mov_b32 v50, 0']; loop = ['L1:', 'v_add_nc_u32 v50, 1, v50', 's_add_u32 s24, s24, 1', 's_cmp_lt_u32 s24, 2', 's_cbranch_scc1 L1']
check({icd.split('/')[-1][:30]: z + ['s_mov_b32 s24, exec_lo'] + loop}, binary=f'{S}/wmain/build/tests/agc_driver_fuzz_tables_tests', icd=icd)
