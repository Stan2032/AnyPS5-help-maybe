"""The same programs planned by two tools, verdict against verdict, plus the truth.  ptcmp.py TOOL_A TOOL_B SEED COUNT GEN(lw|wf|valid) WAVE INPUTS
LOST = A plans it, B refuses it.  UNSOUND = B plans every image as a table although a reading lane had been skipped."""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A; import plantruth; from plantruth import *
ta, tb, seed, count, g, wave, K = A[0], A[1], int(A[2]), int(A[3]), A[4], int(A[5]), int(A[6]); r = random.Random(seed); inp = inputs(r); more = [inputs(random.Random(seed * 1000 + i)) for i in range(K)]
if g == 'valid':
    P = []
    while len(P) < count:
        try: P.append(LW(r, inp, wave, {}))
        except (AssertionError, TypeError): pass
else: P, _ = make(r, inp, wave, count, g)
def kind(v):
    m = re.match(r'images (\d+) tables (\d+)', v); return 'refused' if not m else 'no image' if m[1] == '0' else 'table' if m[1] == m[2] else 'no table' if m[2] == '0' else 'mixed'
def truth(p):
    bad = reads = ran = 0
    for q in [inp] + more:
        try: z = watched(p.a, q, wave, 3000); bad += z.bad; reads += z.reads; ran += 1
        except (rdna.Undefined, rdna.Endless, NotImplementedError, KeyError): pass
    return 'not run' if not ran else 'no read' if not reads else 'skipped' if bad else 'loaded'
RA, RB = plan(ta, P), plan(tb, P); c = collections.Counter()
for i, (p, a, b) in enumerate(zip(P, RA, RB)):
    a, b, t = kind(a), kind(b), truth(p); c[a, b, t] += 1
    if a != 'refused' and b == 'refused': print('LOST', i, RA[i], '->', RB[i][:100], p.sh, flush=True)
    if b == 'table' and t == 'skipped': print('UNSOUND', i, str(p.sh)[:300], flush=True)
print(f'{g} wave{wave} seed {seed}:', {' > '.join(k[:2]) + ' / ' + k[2]: v for k, v in sorted(c.items())})
