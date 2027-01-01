"""Scrambled lane masks: take a generated waterfall program, change one or two mask instructions, run the interpreter for the right answer, then the driver.
scramble.py BIN TAG ICD WAVE SEED COUNT [gen: lw|wf]   Every defined program must be right or refused; WRONG or loud is a finding."""
import sys; import llvmw; from llvmw import *; import rdna
MASK = re.compile(r'^s_(and|or|xor|andn2|mov|and_saveexec|or_saveexec)_(b32|b64) ')
def scramble(r, lines, wave):
    lines = [q.strip() for l in lines for q in l.split('\n') if q.strip()]; E, V = ('exec_lo', 'vcc_lo') if wave == 32 else ('exec', 'vcc'); T = 'b32' if wave == 32 else 'b64'
    at = [i for i, l in enumerate(lines) if MASK.match(l) and MASK.match(l)[2] == T]; regs = set(); done = set()
    for i in at: regs.update(x for x in rdna.split(lines[i])[1] if rdna.REG.match(x))
    regs = sorted(regs | {E, V}); what = []
    for _ in range(r.choice([1, 1, 2, 2, 3])):
        i = r.choice(at)
        if i in done: continue
        m = MASK.match(lines[i]); op, a = rdna.split(lines[i]); k = r.choice(['op', 'op', 'src', 'src', 'src', 'drop', 'dst', 'swap', 'insert']); base, t = m[1], m[2]; old = lines[i]; done.add(i)
        if k == 'op': base = r.choice(['and', 'or', 'xor', 'andn2']) if base in ('and', 'or', 'xor', 'andn2') else {'and_saveexec': 'or_saveexec', 'or_saveexec': 'and_saveexec'}.get(base, base)
        elif k == 'src': j = r.randrange(1, len(a)); a[j] = r.choice(regs + regs + ['-1', '0'])
        elif k == 'dst': a[0] = r.choice(regs)
        elif k == 'swap' and len(a) == 3: a[1], a[2] = a[2], a[1]
        elif k == 'drop': lines[i] = 's_waitcnt 0'; what.append(f'drop {old}'); continue
        elif k == 'insert': lines[i] += f'\ns_{r.choice(["and", "or", "xor", "andn2"])}_{t} {E}, {E}, {r.choice(regs)}'; what.append(f'after {old}: ' + lines[i].split('\n')[-1]); continue
        lines[i] = f's_{base}_{t} ' + ', '.join(a)
        if lines[i] != old: what.append(f'{old} -> {lines[i]}')
    return [q for l in lines for q in l.split('\n')], what
class Mut:
    def __init__(self, p, lines, c, what): self.w = p.w; self.a = lines; self.acc = p.acc; self.v = {p.acc: np.where(c.lanes(), c.vec(p.acc), 0xdeadbeef)}; self.sh = dict(p.sh, what=' ; '.join(what)); self.base = p
    text = wf.W.text
def make(r, inp, wave, count, gen):
    P = []; skipped = collections.Counter()
    while len(P) < count:
        try: p = LW(r, inp, wave, {}) if gen == 'lw' else wf.W(r, inp, wave, {})
        except (AssertionError, TypeError): continue
        lines, what = scramble(r, p.a, wave)
        if not what: continue
        try: c = rdna.run(lines, inp, wave, 3000)
        except rdna.Undefined: skipped['undefined'] += 1; continue
        except rdna.Endless: skipped['endless'] += 1; continue
        q = Mut(p, lines, c, what); q.same = not (q.v[p.acc] != (p.v[p.acc] & M)).any(); P.append(q)
    return P, skipped
if __name__ == '__main__':
    binary, tag, icd, wave, seed, count = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:7]); gen = sys.argv[7] if len(sys.argv) > 7 else 'lw'; r = random.Random(seed); inp = inputs(r); P, sk = make(r, inp, wave, count, gen)
    R = judge(binary, inp, P, icd, f'sc{os.getpid()}'); json.dump([[list(x), {a: str(b) for a, b in p.sh.items()}, p.a, bool(p.same)] for x, p in zip(R, P)], open(f'{S}/wl/scr.{tag}.{gen}.{wave}.{seed}.json', 'w')); c = collections.Counter((x[0], 'same result' if p.same else 'result changed') for x, p in zip(R, P))
    print(f'{tag} {gen} wave{wave} seed {seed} programs {len(P)}', {' / '.join(k): v for k, v in c.items()}, 'skipped', dict(sk))
    for i, (x, p) in enumerate(zip(R, P)):
        if x[0] not in ('ok', 'refused'): print('  ', i, x[0], x[1][:170], '|', p.sh.get('what')[:200], {k: p.sh.get(k) for k in ('style', 'outer', 'wrap', 'mid', 'place', 'sel', 'upd')})
