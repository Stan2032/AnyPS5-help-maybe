"""Regenerate one program of a memf batch, run it alone with the driver's messages, and drop instructions while it still fails.  memmin.py BIN ICD WAVE SEED COUNT N INDEX [kinds]"""
import sys, random, os, subprocess, time
import memf
from memf import *
binary, icd, wave, seed, count, n, idx = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8]); only = sys.argv[8].split(',') if len(sys.argv) > 8 else None
r = random.Random(seed); inp = inputs(r); rw = bytes(r.getrandbits(8) for _ in range(RW)); P = [Mem(r, inp, rw, wave, n, only) for _ in range(count)]; p = P[idx]
t = time.time(); print('alone:', run(binary, inp, rw, [p], icd, f'mn{os.getpid()}'), f'{time.time() - t:.1f}s')
for sp, what, lines in p.log: print(sp, what, ' ; '.join(l for l in lines if not l.startswith('s_waitcnt')))
