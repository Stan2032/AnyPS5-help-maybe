"""Run programs of an llvmw batch alone and show chosen stderr lines.  lwone.py BIN WAVE SEED PER FORCE PATTERN [n]"""
import sys; import llvmw; from llvmw import *
import subprocess as sp
binary, wave, seed, per, force, pat = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), json.loads(sys.argv[5]), sys.argv[6]; r = random.Random(seed); inp = inputs(r); P, K = [], []
for place, outer, mid in itertools.product(['before', 'then'], OUTERS, MIDS):
    if place == 'then' and mid == 'none' or any(force.get(k, v) != v for k, v in (('place', place), ('outer', outer), ('mid', mid))): continue
    n = 0
    while n < per:
        try: P.append(LW(r, inp, wave, dict(force, place=place, outer=outer, mid=mid))); K.append((place, outer, mid)); n += 1
        except AssertionError: pass
real = sp.run; last = {}
def keep(*a, **k): q = real(*a, **k); last['q'] = q if 'fuzz' in str(a[0]) else last.get('q'); return q
wf.subprocess.run = keep
for i, p in enumerate(P[:int(sys.argv[7]) if len(sys.argv) > 7 else None]):
    y = batch(binary, inp, [p], S + '/mesa/lvp32l.json', f'lo{os.getpid()}')[0]; q = last['q']; t = '\n'.join(z.decode(errors='replace') if isinstance(z, bytes) else z for z in (q.stderr, q.stdout) if z)
    print(K[i], {k: p.sh.get(k) for k in ('sel', 'cmp', 'pre', 'wrap')}, y[0], collections.Counter(l[:400] for l in t.split('\n') if re.search(pat, l)).most_common(6))
