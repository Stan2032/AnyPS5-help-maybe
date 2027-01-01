"""Which lanes and words of one memory program differ, per 8-lane group.  lanes8.py BIN ICD WAVE SEED COUNT N INDEX [kinds]
Also tries: every s_cbranch_execz removed (EXEC masks kept)."""
import sys, random, os, struct, subprocess, copy
import numpy as np, memf
from memf import *
binary, icd, wave, seed, count, n, idx = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8]); only = sys.argv[8].split(',') if len(sys.argv) > 8 else None
r = random.Random(seed); inp = inputs(r); rw = bytes(r.getrandbits(8) for _ in range(RW)); P = [Mem(r, inp, rw, wave, n, only) for _ in range(count)]; p = P[idx]
env = dict(os.environ, VK_ICD_FILENAMES=icd, LP_NATIVE_VECTOR_WIDTH=os.environ.get('LPW', '1024'), MESA_SHADER_CACHE_DISABLE='true', ANYPS5_REQUIRE_VULKAN='1', ANYPS5_NO_SHADER_CACHE='1', XDG_RUNTIME_DIR='/tmp/claude-0/s/148478877255/scratchpad/flip/xdg')
def go(lines, tag):
    c = assemble([(wave, lines)])[0]; f = D + f'l8{os.getpid()}{tag}'
    with open(f + '.in', 'wb') as h: h.write(struct.pack('<I', 1)); h.write(inp.astype('<u4').tobytes()); h.write(rw); h.write(struct.pack('<II', wave, len(c))); h.write(c.tobytes())
    q = subprocess.run([binary, f + '.in', f + '.out'], env=env, capture_output=True, timeout=300); d = open(f + '.out', 'rb').read(); st, ln = struct.unpack_from('<II', d, 0); msg = d[8:8 + ln].decode(errors='replace'); O = np.frombuffer(d, '<u4', 4096, 8 + ln).reshape(64, 64); R = d[8 + ln + 16384:8 + ln + 16384 + RW]
    for x in ('.in', '.out'): os.unlink(f + x)
    return st, msg, O, R
def show(name, lines):
    st, msg, O, R = go(lines, 'a')
    if st: print(name, 'refused', msg[:200]); return
    W = np.zeros((wave, 64), dtype=np.uint64)
    for i, v in enumerate(POOL):
        for l in range(wave): W[l, i] = p.v[v][l]
    W[:, 24:40] = np.frombuffer(bytes(p.lds[:64 * wave]), '<u4').reshape(wave, 16)
    bad = (O[:wave, :40] != W[:, :40]); dead = (O[:wave, :40] == 0xdeadbeef)
    print(name, 'wrong lanes', [l for l in range(wave) if bad[l].any()], 'words', sorted({int(w) for w in np.argwhere(bad)[:, 1]}), 'never written lanes', [l for l in range(wave) if dead[l].any()], 'words', sorted({int(w) for w in np.argwhere(dead)[:, 1]}), 'buffer', 'same' if R == bytes(p.rw) else 'differs')
print('partly masked regions:')
for sp, what, lines in p.log:
    if sp == 'exec' or True: print('  ', sp, what, ' ; '.join(l for l in lines if not l.startswith('s_waitcnt')))
show('as generated   ', p.a)
show('no skip branch ', [l for l in p.a if not l.startswith('s_cbranch_execz')])
