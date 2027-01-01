"""Refused valid programs in which every reading lane had loaded: which shapes?  ptshape.py TOOL SEED COUNT WAVE"""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A; import plantruth; from plantruth import *
tool, seed, count, wave = A[0], int(A[1]), int(A[2]), int(A[3]); r = random.Random(seed); inp = inputs(r); more = [inputs(random.Random(seed * 1000 + i)) for i in range(4)]; P = []
while len(P) < count:
    try: P.append(LW(r, inp, wave, {}))
    except (AssertionError, TypeError): pass
R = plan(tool, P); t = collections.defaultdict(collections.Counter); ex = {}
for i, (p, v) in enumerate(zip(P, R)):
    bad = reads = 0
    for q in [inp] + more:
        try: z = watched(p.a, q, wave, 3000); bad += z.bad; reads += z.reads
        except (rdna.Undefined, rdna.Endless, NotImplementedError, KeyError): pass
    if not reads: continue
    k = ('table' if 'refused' not in v else 'REFUSED') + (' skipped' if bad else ' loaded')
    for a in ('place', 'outer', 'mid', 'wrap', 'style', 'sel', 'upd', 'src', 'junk'): t[a, str(p.sh.get(a))[:20]][k] += 1
    if k == 'REFUSED loaded': ex.setdefault((p.sh.get('place'), p.sh.get('outer'), p.sh.get('mid'), str(p.sh.get('src'))[:12], p.sh.get('style')), (i, v[:120]))
for k in sorted(t, key=str): print(k, dict(t[k]))
for k, e in sorted(ex.items(), key=str)[:40]: print('   ', k, e)
