import sys; which = sys.argv[1]; wave = int(sys.argv[2])
import hand; from hand import check, S
E = 'exec_lo' if wave == 32 else 'exec'; z = ['v_mov_b32 v50, 0']
def loop(r='s24', n=2, op='s_cmp_lt_u32', step='s_add_u32'): return ['L1:', 'v_add_nc_u32 v50, 1, v50', f'{step} {r}, {r}, 1', f'{op} {r}, {n}', 's_cbranch_scc1 L1']
P = {
 'loop from exec_lo': z + ['s_mov_b32 s24, exec_lo'] + loop(),
 'loop from -1': z + ['s_mov_b32 s24, -1'] + loop(),
 'loop from a copy of exec_lo': z + ['s_mov_b32 s23, exec_lo', 's_add_u32 s24, s23, 0'] + loop(),
 'loop from vcc_lo (all on)': z + ['v_cmp_eq_u32 vcc_lo, 0, 0' if wave == 32 else 'v_cmp_eq_u32 vcc, 0, 0', 's_mov_b32 s24, vcc_lo'] + loop(),
 'loop from exec, until 0': z + ['s_mov_b32 s24, exec_lo', 'L1:', 'v_add_nc_u32 v50, 1, v50', 's_add_u32 s24, s24, 1', 's_cmp_lg_u32 s24, 3', 's_cbranch_scc1 L1'],
 'clear lowest bit each time': z + ['s_mov_b32 s24, exec_lo', 'L1:', 'v_add_nc_u32 v50, 1, v50', 's_add_u32 s25, s24, -1', 's_and_b32 s24, s24, s25', 's_cmp_lg_u32 s24, 0', 's_cbranch_scc1 L1'],
}
check(P, binary=f'{S}/{which}/build/tests/agc_driver_fuzz_tables_tests', wave=wave)
