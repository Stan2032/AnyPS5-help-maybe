import sys, os, re, subprocess; import hand; from hand import *; import wf
z = ['v_mov_b32 v50, 0']; loop = ['L1:', 'v_add_nc_u32 v50, 1, v50', 's_add_u32 s24, s24, 1', 's_cmp_lt_u32 s24, 2', 's_cbranch_scc1 L1']
os.environ['APS5_DUMP_SPIRV'] = 'all'; os.environ['APS5_DUMP_IR'] = 'all'; real = subprocess.run
def keep(*a, **k): q = real(*a, **k); open(f'{S}/wl/dumpone.txt', 'wb').write((q.stdout or b'') + b'\n=====STDERR\n' + (q.stderr or b'')); return q
wf.subprocess.run = keep; check({'dump': z + ['s_mov_b32 s24, exec_lo'] + loop}, binary=f'{S}/wmain/build/tests/agc_driver_fuzz_tables_tests', icd='/usr/share/vulkan/icd.d/lvp_icd.json')
