import sys, random, time, re
from flow3 import *; from fuzz import env
def check(binary, inp, items, tag, e):
    texts = []
    for k, (f, body) in enumerate(items): texts.append((f.wave, [re.sub(r'\bL(\d+)\b', rf'P{k}_\1', l) for l in f.text(body)]))
    res, pr = run(binary, inp, texts, tag, e); out = []
    for (f, body), (st, msg, got) in zip(items, res):
        if st: out.append(('err', msg)); continue
        want, _ = f.expect(inp, body); d = np.argwhere(got[:f.wave, :want.shape[1]] != want)
        out.append(('ok', None) if len(d) == 0 else ('bad', [(int(l), int(c), int(got[l, c]), int(want[l, c])) for l, c in d[:4]] + [len(d)]))
    return out, pr
def shrink(binary, inp, f, tag, e, kind):
    def variants(b):
        for i, n in enumerate(b):
            yield b[:i] + b[i + 1:]
            if n[0] == 'if':
                yield b[:i] + n[3] + b[i + 1:]
                if n[4] is not None: yield b[:i] + [n[:4] + (None,) + n[5:]] + b[i + 1:]
                for v in variants(n[3]): yield b[:i] + [n[:3] + (v,) + n[4:]] + b[i + 1:]
                if n[4]:
                    for v in variants(n[4]): yield b[:i] + [n[:4] + (v,) + n[5:]] + b[i + 1:]
            elif n[0] == 'sif':
                yield b[:i] + n[3] + b[i + 1:]
                for v in variants(n[3]): yield b[:i] + [n[:3] + (v,) + n[4:]] + b[i + 1:]
                if n[4]:
                    for v in variants(n[4]): yield b[:i] + [n[:4] + (v,)] + b[i + 1:]
            elif n[0] in ('loop', 'dloop'):
                for v in variants(n[-1]): yield b[:i] + [n[:-1] + (v,)] + b[i + 1:]
    body = f.body
    for _ in range(40):
        vs = list(variants(body)); r, _ = check(binary, inp, [(f, v) for v in vs], tag + 's', e); print('   shrink round', len(vs), 'variants', len(f.asm(body)), 'lines', flush=True); hit = [v for v, x in zip(vs, r) if x[0] == kind]
        if not hit: break
        body = min(hit, key=lambda b: len(f.asm(b)))
    return body
if __name__ == '__main__':
    binary, seed, count, tag, icd, size = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], int(sys.argv[6]); e = env(icd)
    r = random.Random(seed); inp = inputs(r); t = time.time(); items = [(Flow(r, int(os.environ.get('WAVE', 0)) or r.choice([32, 64]), size), None) for _ in range(count)]
    res, pr = check(binary, inp, items, tag, e); errs = {}
    if len(res) != count: print('RUNNER STOPPED after', len(res), 'rc', pr.returncode, pr.stderr.decode(errors='replace')[-500:])
    for n, x in enumerate(res):
        if x[0] == 'err': errs.setdefault(re.sub(r'0x[0-9a-f]+|\d+', '#', x[1])[:170], []).append(n)
    bad = [n for n, x in enumerate(res) if x[0] == 'bad']; print(f'{tag}: seed={seed} programs={len(res)} refused={sum(map(len, errs.values()))} wrong={len(bad)} in {time.time() - t:.0f}s', flush=True)
    for k, v in sorted(errs.items(), key=lambda q: -len(q[1]))[:8]: print('  refused', len(v), 'first', v[0], k)
    for n in bad[:int(sys.argv[7]) if len(sys.argv) > 7 else 2]:
        f = items[n][0]; b = shrink(binary, inp, f, tag, e, 'bad'); q, _ = check(binary, inp, [(f, b)], tag + 's', e); print(f'  wrong program {n} wave{f.wave}:', res[n][1], '-> shrunk', q[0]); print('    ' + '\n    '.join(f.asm(f.init) + ['-- body'] + f.asm(b)))
