"""One wide operation per program, every lane, results grouped by instruction form."""
import sys, random, re, collections
from fuzz import *; from wide import Wide
binary, seed, count, icd, wave, kinds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), sys.argv[6].split(',')
r = random.Random(seed); inp = inputs(r); P = []
for i in range(count):
    p = Wide(r, inp, wave, 0); getattr(p, 'do_' + r.choice(kinds))(); P.append(p)
P = [p for p in P if p.ops]
res, pr = run(binary, inp, [(wave, p.text(outs=p.ops[-60:])) for p in P], f'one{os.getpid()}', env(icd)); g = collections.defaultdict(list)
for p, (st, msg, got) in zip(P, res):
    k = re.sub(r'\b[vs]\[?\d+(:\d+\])?|0x[0-9a-f]+|(?<=[:,\[ ])\d+', '#', [l for l in p.asm if not l.startswith('v_mov_b32 ')][-1]) if len(p.asm) > 0 else '?'
    b = ('REFUSED ' + msg[:120]) if st else compare(p, p.ops[-60:], got); g[k].append((p, b))
bad = {k: [x for x in v if x[1]] for k, v in g.items()}; print(f'wave{wave}: programs', len(res), 'forms', len(g), 'forms with a difference', sum(1 for v in bad.values() if v))
for k, v in sorted(bad.items(), key=lambda x: -len(x[1]))[:int(sys.argv[7]) if len(sys.argv) > 7 else 14]:
    if v: p, b = v[0]; print(f'{len(v)}/{len(g[k])} {k}\n      e.g. {p.asm[-2:]} -> {b if isinstance(b, str) else [(f"v{x[1]}", "lane", x[2], hex(x[3]), "want", hex(x[4]), x[5]) for x in b[:2]]}')

for x in ('in', 'out'): os.unlink(f'{S}/fz/one{os.getpid()}.{x}')
