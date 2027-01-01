"""Print one program of a wf.py batch: wfshow.py WAVE SEED COUNT INDEX"""
import sys; import wf; from wf import *
wave, seed, count, n = map(int, sys.argv[1:5]); r = random.Random(seed); inp = inputs(r); P = []
while len(P) < count:
    try: P.append(W(r, inp, wave, {}))
    except AssertionError: pass
print({k: v for k, v in P[n].sh.items()}); print('\n'.join(P[n].a))
