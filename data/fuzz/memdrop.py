"""Shrink a program whose dispatch writes nothing.  memdrop.py BIN ICD WAVE SEED COUNT N INDEX [kinds]"""
import sys, random, os, subprocess, struct
from concurrent.futures import ProcessPoolExecutor
import numpy as np, memf
from memf import *
binary, icd, wave, seed, count, n, idx = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8]); only = sys.argv[8].split(',') if len(sys.argv) > 8 else None
r = random.Random(seed); inp = inputs(r); rw = bytes(r.getrandbits(8) for _ in range(RW)); P = [Mem(r, inp, rw, wave, n, only) for _ in range(count)]; p = P[idx]
env = dict(os.environ, VK_ICD_FILENAMES=icd, LP_NATIVE_VECTOR_WIDTH='1024', MESA_SHADER_CACHE_DISABLE='true', ANYPS5_REQUIRE_VULKAN='1', ANYPS5_NO_SHADER_CACHE='1', XDG_RUNTIME_DIR='/tmp/claude-0/s/148478877255/scratchpad/flip/xdg')
steps = [l for _, _, l in p.log]; flat = [x for l in steps for x in l]; first = next(i for i in range(len(p.a)) if p.a[i:i + len(flat)] == flat); head, tail = p.a[:first], p.a[first + len(flat):]
def text(keep): return head + [x for i in keep for x in steps[i]] + tail
def empty(keeps, tag):
    f = D + f'md{os.getpid()}{tag}'; codes = assemble([(wave, text(k)) for k in keeps])
    with open(f + '.in', 'wb') as h:
        h.write(struct.pack('<I', len(codes))); h.write(inp.astype('<u4').tobytes()); h.write(rw)
        for c in codes: h.write(struct.pack('<II', wave, len(c))); h.write(c.tobytes())
    q = subprocess.run([binary, f + '.in', f + '.out'], env=env, capture_output=True, timeout=300); d = open(f + '.out', 'rb').read(); at = 0; out = []
    for _ in keeps:
        st, ln = struct.unpack_from('<II', d, at); at += 8; msg = d[at:at + ln].decode(errors='replace').strip(); at += ln; w = struct.unpack_from('<I', d, at)[0]; at += 16384 + RW; out.append('refused ' + msg[:80] if st else w == 0xdeadbeef)
    for x in ('.in', '.out'): os.unlink(f + x)
    return out, q.stderr.decode(errors='replace')
def job(c): return empty(c, "x")[0] if c else []
if __name__ == "__main__":
    keep = list(range(len(steps))); o, err = empty([keep], 'a'); print('whole program:', o); print('driver says:', err.strip()[-700:] or '(nothing)')
    while len(keep) > 1:
        c = [[k for k in keep if k != x] for x in keep]; h = [c[i::3] for i in range(3)]
        with ProcessPoolExecutor(3) as ex: R = list(ex.map(job, h))
        ok = [k for g, b in zip(h, R) for k, e in zip(g, b) if e is True]
        if not ok: break
        keep = min(ok, key=len)
    print('needed:'); [print('  ', *p.log[i][:2], ' ; '.join(l for l in steps[i] if not l.startswith('s_waitcnt'))) for i in keep]
    e, _ = empty([[]], 'e'); print('with no steps at all:', e)
