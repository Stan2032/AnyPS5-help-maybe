"""Which loop forms are right / refused / faulted on two builds.  forms.py OUT WAVE SEED  (prints one row per form)
Each form is the same for the outer and the inner loop."""
import sys, collections, itertools, json, random, os
import wf; from wf import *
S_ = '/tmp/claude-0/s/148478877255/scratchpad'; icd = S_ + '/mesa/lvp32l.json'; binary, tag, wave, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); wraps = json.loads(sys.argv[5]) if len(sys.argv) > 5 else [('if', 'plain'), ('none', 'nested'), ('if', 'nested'), ('loop', 'plain')]
r = random.Random(seed); inp = inputs(r); P = []; K = []
for wrap, inner in wraps:
    for upd, sel, cmp_ in itertools.product(['xor', 'andn2rem', 'andn2ex'], ['rfl', 'ff1'], ['x32', 'v32', 'x64', 'v64']):
        f = {'wrap': wrap, 'inner': inner, 'count': 1, 'kind': 'image', 'src': 'vload', 'upd': upd, 'sel': sel, 'cmp': cmp_, 'drop': 0}
        try: P.append(W(r, inp, wave, f)); K.append((wrap, inner, upd, sel, cmp_))
        except AssertionError: K.append(None); P.append(None)
K2 = [k for k in K if k]; P2 = [p for p in P if p]; R = []
for i in range(0, len(P2), 24): R += batch(binary, inp, P2[i:i + 24], icd, f'fm{tag}{os.getpid()}')
json.dump([[list(k), list(x)] for k, x in zip(K2, R)], open(f'{S_}/wl/forms.{tag}.{wave}.{seed}.json', 'w'))
t = collections.defaultdict(collections.Counter)
for k, x in zip(K2, R): t[k[:4]].update([x[0]])
for k in t: print(' '.join(f'{z:9}' for z in k), dict(t[k]))
