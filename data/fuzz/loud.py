"""Re-run given programs of a wrich seed one at a time and show what the runner logged."""
import sys; import wrich; from wrich import *
binary, icd = sys.argv[1], sys.argv[2]
for spec in sys.argv[3:]:
    seed, count, wave, *ids = map(int, re.split('[:,]', spec)); r = random.Random(seed); inp = inputs(r); P = []
    while len(P) < count:
        try: P.append(W(r, inp, wave, {}))
        except AssertionError: pass
    for i in ids:
        p = P[i]; tx = [(p.w, [re.sub(r'\bL(\d+)\b', r'P0_\1', l) for l in p.text()])]; res, pr = run(binary, inp, tx, f'ld{os.getpid()}', env(icd)); g = res[0][2][:p.w, 0]
        t = '\n'.join(q.decode(errors='replace') if isinstance(q, bytes) else q for q in (pr.stderr, pr.stdout) if q); hit = [l for l in t.split('\n') if re.search(r'InvalidDescriptor|fault|bda|address|lost|refus', l, re.I) and not re.search(r'features|write-watch|probe|udmabuf', l)]
        st = res[0][0]; ok = bool((g == (p.v[p.acc] & M)).all())
        print(seed, i, 'status', st, 'right' if ok else 'not right', 'untouched', int((g == 0xdeadbeef).sum()), '/', p.w, '|', len(hit), 'lines |', (hit[0][:260] if hit else 'NOTHING LOGGED'))
