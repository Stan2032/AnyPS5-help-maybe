"""Recompile + run cost of N reads of one per-lane texture choice (two fixed T#s) inside its loop; compiles only with the fix."""
import sys, resource, copy; import pick2; from pick2 import *
binary, icd = sys.argv[1], sys.argv[2]; r = random.Random(5); inp = inputs(r); Q_.inp = inp
f = {'kind': 'image', 'src': sys.argv[3], 'drop': 0, 'inner': 'plain', 'wrap': 'none', 'count': 1, 'sel': 'rfl', 'cmp': 'x32', 'upd': 'xor', 'order': 'order'}
base = None
while base is None:
    try: base = Q_(r, inp, 32, f)
    except AssertionError: pass
j = [i for i, l in enumerate(base.a) if 'image_load' in l][0]; d = int(re.search(r'image_load v(\d+)', base.a[j]).group(1)); acc = base.acc
for n in map(int, sys.argv[4:]):
    q = copy.copy(base); q.a = base.a[:j] + [base.a[j], f'v_add_nc_u32 v{acc}, v{acc}, v{d}'] * n + base.a[j + 1:]; t = []
    for _ in range(2):
        a = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime; tx = [(q.w, [re.sub(r'\bL(\d+)\b', r'P0_\1', l) for l in q.text()])]; R, pr = run(binary, inp, tx, f'c2{os.getpid()}', env(icd)); ms = re.findall(r'RECOMPILE ms ([\d.]+) words (\d+)', (pr.stderr or b'').decode(errors='replace')); t.append(resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - a)
    print(n, 'reads status', R[0][0], R[0][1][:160], 'recompile ms, words', ms, 'total user seconds', ' '.join(f'{x:.2f}' for x in sorted(t)), flush=True)
