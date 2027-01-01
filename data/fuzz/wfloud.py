"""Every program of a wf.py batch that is not right, run alone: what does the driver log?   wfloud.py BIN ICD WAVE SEED COUNT"""
import sys; import wf; from wf import *
binary, icd, wave, seed, count = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); r = random.Random(seed); inp = inputs(r); P = []
while len(P) < count:
    try: P.append(W(r, inp, wave, {}))
    except AssertionError: pass
R = batch(binary, inp, P, icd, f'wl{os.getpid()}'); print(f'wave{wave} seed {seed}', dict(collections.Counter(x[0] for x in R)))
import subprocess as sp
real = sp.run; last = {}
def keep(*a, **k): q = real(*a, **k); last['q'] = q if 'fuzz' in str(a[0]) else last.get('q'); return q
sp.run = keep; wf.subprocess.run = keep
for i, x in enumerate(R):
    if x[0] in ('ok', 'refused'): continue
    y = batch(binary, inp, [P[i]], icd, f'wl{os.getpid()}')[0]; q = last.get('q'); t = '\n'.join(z.decode(errors='replace') if isinstance(z, bytes) else z for z in (q.stderr, q.stdout) if z) if q else ''
    hit = [l for l in t.split('\n') if re.search(r'failed|InvalidDescriptor|fault|lost', l, re.I) and not re.search('features|write-watch|probe|lane-operations|image-lod', l)]
    print(i, {k: P[i].sh.get(k) for k in ('inner', 'wrap', 'src', 'count')}, x[0], x[1][:90], '| alone:', y[0], '| driver:', (hit[0][:330] if hit else 'NOTHING LOGGED'))
