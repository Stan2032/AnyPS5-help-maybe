import sys, itertools, collections; from wf import *
binary, icd, wave, reps = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); force = json.loads(sys.argv[5]); axes = json.loads(sys.argv[6]); r = random.Random(77); inp = inputs(r); P = []; L = []
for c in itertools.product(*axes.values()):
    for _ in range(reps):
        while True:
            try: P.append(W(r, inp, wave, {**force, **dict(zip(axes, c))})); break
            except AssertionError: pass
        L.append(c)
R = batch(binary, inp, P, icd, f'gr{os.getpid()}'); t = collections.defaultdict(list); [t[c].append({'ok': '.', 'refused': 'R', 'wrong': 'W', 'fault': 'F', 'stop': 'S'}[x[0]]) for c, x in zip(L, R)]
print(list(axes)); [print('  ', ' '.join(map(str, c)), ''.join(v)) for c, v in t.items()]
for x in ('in', 'out'): os.unlink(f'{S}/fz/gr{os.getpid()}.{x}')
