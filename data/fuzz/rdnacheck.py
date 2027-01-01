"""Control: the interpreter must agree with the generators on unscrambled programs."""
import sys; import llvmw; from llvmw import *; import rdna
r = random.Random(int(sys.argv[1])); inp = inputs(r); n = bad = 0
for w in (32, 64):
    for cls in (LW, wf.W):
        for i in range(int(sys.argv[2])):
            try: p = cls(r, inp, w, {})
            except AssertionError: continue
            try: c = rdna.run(p.a, inp, w)
            except Exception as e: print(cls.__name__, w, type(e).__name__, e); bad += 1; continue
            n += 1; x = c.vec(p.acc); y = p.v[p.acc] & M
            if (x != y).any(): bad += 1; l = int(np.flatnonzero(x != y)[0]); print(cls.__name__, w, i, 'lane', l, hex(int(x[l])), 'model', hex(int(y[l])), p.sh)
print('programs', n, 'differences', bad)
