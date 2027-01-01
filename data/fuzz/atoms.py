"""One global atomic or store per program: which ones reach memory?  atoms.py BIN ICD WAVE PART PARTS"""
import sys, random, os, subprocess, struct, collections
import numpy as np, memf
from memf import *
binary, icd, wave, part, parts = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
r = random.Random(5); inp = inputs(r); rw = bytes(r.getrandbits(8) for _ in range(RW)); p = Mem(r, inp, rw, wave, 0); first = next(i for i, l in enumerate(p.a) if l.startswith('s_and_b32 s21')) + 1; head, tail = p.a[:first], p.a[first:]
V64 = ['v_add_co_u32 v12, vcc_lo, s20, v1', 'v_mov_b32 v13, s21', 'v_add_co_ci_u32_e32 v13, vcc_lo, 0, v13, vcc_lo'] if wave == 32 else ['v_add_co_u32 v12, vcc, s20, v1', 'v_mov_b32 v13, s21', 'v_add_co_ci_u32_e32 v13, vcc, 0, v13, vcc']
C = []
for op in ATOM:
    for x2 in ('', '_x2'):
        for glc in (False, True):
            for sg in (False, True):
                n = 2 if x2 else 1; d = 'v18' if n == 1 else 'v[18:19]'; data = d if op != 'cmpswap' else ('v[18:19]' if n == 1 else 'v[18:21]')
                C.append(((op + x2, 'returns' if glc else 'no return', 'sgpr base' if sg else 'vgpr pair'), ([] if sg else V64) + [f'global_atomic_{op}{x2} ' + (f'{d}, ' if glc else '') + ('v1, ' if sg else 'v[12:13], ') + data + (', s[20:21]' if sg else ', off') + ' offset:16' + (' glc' if glc else '')]))
for st in ('byte', 'short', 'dword', 'dwordx2', 'dwordx3', 'dwordx4', 'byte_d16_hi', 'short_d16_hi'):
    for sg in (False, True):
        n = {'dwordx2': 2, 'dwordx3': 3, 'dwordx4': 4}.get(st, 1); d = 'v18' if n == 1 else f'v[18:{17 + n}]'; C.append((('store_' + st, 'no return', 'sgpr base' if sg else 'vgpr pair'), ([] if sg else V64) + [f'global_store_{st} ' + ('v1, ' if sg else 'v[12:13], ') + d + (', s[20:21]' if sg else ', off') + ' offset:16']))
C = C[part::parts]; codes = assemble([(wave, head + c + ['s_waitcnt 0', 's_waitcnt_vscnt null, 0'] + tail) for _, c in C]); f = D + f'at{os.getpid()}'
env = dict(os.environ, VK_ICD_FILENAMES=icd, LP_NATIVE_VECTOR_WIDTH='1024', MESA_SHADER_CACHE_DISABLE='true', ANYPS5_REQUIRE_VULKAN='1', ANYPS5_NO_SHADER_CACHE='1', XDG_RUNTIME_DIR='/tmp/claude-0/s/148478877255/scratchpad/flip/xdg')
with open(f + '.in', 'wb') as h:
    h.write(struct.pack('<I', len(codes))); h.write(inp.astype('<u4').tobytes()); h.write(rw)
    for c in codes: h.write(struct.pack('<II', wave, len(c))); h.write(c.tobytes())
q = subprocess.run([binary, f + '.in', f + '.out'], env=env, capture_output=True, timeout=600); d = open(f + '.out', 'rb').read(); at = 0
for k, c in C:
    if at + 8 > len(d): print('STOPPED', *k, q.returncode); continue
    st, ln = struct.unpack_from('<II', d, at); at += 8; msg = d[at:at + ln].decode(errors='replace').strip(); at += ln; w = struct.unpack_from('<I', d, at)[0]; at += 16384; changed = d[at:at + RW] != rw; at += RW
    print('refused' if st else 'DROPPED' if w == 0xdeadbeef else 'ran' if changed else 'ran, memory unchanged', *k, msg[:150], sep=' | ')
for x in ('.in', '.out'): os.unlink(f + x)
