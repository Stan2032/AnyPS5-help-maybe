"""A loop of layers that reloads the T# only in some lanes: v60..67 keep the T# of the pass before.  stale.py LIBDIR...  (one child per library)"""
import sys, os, subprocess
S = '/tmp/claude-0/s/148478877255/scratchpad'
if len(sys.argv) > 1 and sys.argv[1] != 'child':
    for l in sys.argv[1:]: e = dict(os.environ, LD_LIBRARY_PATH=f'{S}/wl/{l}'); print('==', l, flush=True); subprocess.run([sys.executable, __file__, 'child'], env=e)
    sys.exit()
sys.argv = ['x']; from hand import check
LOAD = lambda k: [f'buffer_load_dwordx4 v[60:63], v{k}, s[8:11], 0 idxen', f'buffer_load_dwordx4 v[64:67], v{k}, s[8:11], 0 idxen offset:16', 's_waitcnt 0']
WF = ['W:'] + [f'v_readfirstlane_b32 s{32 + i}, v{60 + i}' for i in range(8)] + ['v_cmp_eq_u64 s28, s[32:33], v[60:61]'] + [x for i in (2, 4, 6) for x in (f'v_cmp_eq_u64 s29, s[{32 + i}:{33 + i}], v[{60 + i}:{61 + i}]', 's_and_b32 s28, s28, s29')] + ['s_and_saveexec_b32 s28, s28', 'image_load v70, v[72:73], s[32:39] dmask:0x1 dim:SQ_RSRC_IMG_2D unorm', 's_xor_b32 exec_lo, exec_lo, s28', 's_cbranch_execnz W']
def prog(start, reload_, upd='xor'):
    o = ['v_mov_b32 v50, 0', 'v_and_b32 v72, 7, v0', 'v_mov_b32 v73, 0', 'v_mov_b32 v70, 0']
    if start == 'zero': o += [f'v_mov_b32 v{60 + i}, 0' for i in range(8)]
    if start in ('fixed', 'all'): o += ['v_mov_b32 v74, 2' if start == 'fixed' else 'v_and_b32 v74, 7, v0'] + LOAD(74)
    if start == 'scalar': o += ['s_buffer_load_dwordx8 s[40:47], s[8:11], 0x40', 's_waitcnt 0'] + [f'v_mov_b32 v{60 + i}, s{40 + i}' for i in range(8)]
    o += ['v_and_b32 v75, 3, v0', 's_mov_b32 s24, 0', 's_mov_b32 s20, exec_lo', 'LAYER:', 'v_add_nc_u32 v74, v0, v75', 'v_and_b32 v74, 7, v74', 's_mov_b32 s25, exec_lo'] + reload_ + LOAD(74) + ['s_mov_b32 exec_lo, s25'] + WF + ['s_mov_b32 exec_lo, s25', 's_waitcnt 0', 'v_mul_u32_u24 v50, 3, v50', 'v_add_nc_u32 v50, v50, v70', 'v_cmp_eq_u32 vcc_lo, 0, v75', 'v_add_nc_u32 v75, -1, v75', 's_or_b32 s24, vcc_lo, s24', 's_andn2_b32 exec_lo, exec_lo, s24', 's_cbranch_execnz LAYER', 's_mov_b32 exec_lo, s20']
    return o
P = {}
for start in ('zero', 'scalar', 'fixed', 'all', 'none'):
    P[f'{start}: reload every pass'] = prog(start, [])
    P[f'{start}: no reload in one pass'] = prog(start, ['v_cmpx_ne_u32 2, v75'])
import subprocess as sp, wf
real = sp.run
def keep(*a, **k):
    q = real(*a, **k)
    if 'fuzz' in str(a[0]):
        t = (q.stderr or b'').decode(errors='replace') + (q.stdout or b'').decode(errors='replace'); print('     log:', ' ~ '.join(l[:230] for l in t.splitlines() if __import__('re').search(r'BDA|fault|reason|failed: |guard|image table|descriptor web|shader 0x|refus', l) and 'udmabuf' not in l)[:900], flush=True)
    return q
if os.environ.get('LOGS'): sp.run = keep; wf.subprocess.run = keep
check({k: v for k, v in P.items() if os.environ.get('ONLY', '') in k})
