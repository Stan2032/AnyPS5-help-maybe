"""Chains of f32 operations with modifiers, clamp and omod. Lanes that meet a denormal, or a zero whose sign min/max may choose, are excluded from there on."""
import sys, os, random, time, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import *; from fuzz import env, S
from fractions import Fraction
import math
F = np.float32; np.seterr(all='ignore')
fb = lambda b: np.asarray(b, dtype=np.uint32).view(F); bf = lambda f: np.asarray(f, dtype=F).view(np.uint32).astype(np.int64)
FI = [0, 0x80000000, 0x3f800000, 0xbf800000, 0x3f000000, 0xbf000000, 0x40000000, 0xc0000000, 0x40800000, 0x3e800000, 0x7f800000, 0xff800000, 0x7fc00000, 0x7f7fffff, 0xff7fffff, 0x00800000, 0x80800000, 0x3f7fffff, 0x3f800001, 0x4b000000, 0x4b800000, 0xcb000001, 0x4f000000, 0xcf000000, 0x4f800000, 0x4effffff, 0x3fc00000, 0x40200000, 0xbfc00000, 0x40490fdb, 0x3e22f983, 0x42280000, 0x3eaaaaab]
def r32(q):  # exact fraction -> f32, nearest even
    if q == 0: return F(0)
    n = abs(q); e = 0; x = n
    e = n.numerator.bit_length() - n.denominator.bit_length() - 24
    while n / (Fraction(2) ** e) >= 1 << 24: e += 1
    while n / (Fraction(2) ** e) < 1 << 23: e -= 1
    e = max(e, -149); m = n / (Fraction(2) ** e); i = m.numerator // m.denominator; d = m - i
    if d > Fraction(1, 2) or d == Fraction(1, 2) and i & 1: i += 1
    v = Fraction(i) * Fraction(2) ** e; f = F(np.inf) if v >= Fraction(2) ** 128 else F(float(v)); return -f if q < 0 else f
def fma(a, b, c):
    out = []
    for x, y, z in zip(a.tolist(), b.tolist(), c.tolist()):
        if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(z)): out.append(F(np.float64(x) * np.float64(y) + np.float64(z)) if not (math.isfinite(x) and math.isfinite(y)) else F(z)); continue
        q = Fraction(x) * Fraction(y) + Fraction(z); out.append(r32(q) if q != 0 else F(np.float64(x) * np.float64(y) + np.float64(z)))
    return np.array(out, dtype=F)
mn = lambda a, b: np.where(np.isnan(a), b, np.where(np.isnan(b), a, np.where(a < b, a, b))).astype(F)
mx = lambda a, b: np.where(np.isnan(a), b, np.where(np.isnan(b), a, np.where(a > b, a, b))).astype(F)
zz = lambda *t: np.any([(t[i] == 0) & (t[j] == 0) & (np.signbit(t[i]) != np.signbit(t[j])) for i in range(len(t)) for j in range(i)], axis=0)
def med(a, b, c): n = np.isnan(a) | np.isnan(b) | np.isnan(c); lo = mn(mn(a, b), c); m = np.sort(np.stack([a, b, c]), axis=0)[1]; return np.where(n, lo, m).astype(F)
OP2 = {'v_add_f32': lambda a, b: a + b, 'v_sub_f32': lambda a, b: a - b, 'v_subrev_f32': lambda a, b: b - a, 'v_mul_f32': lambda a, b: a * b, 'v_min_f32': mn, 'v_max_f32': mx, 'v_mul_legacy_f32': lambda a, b: np.where((a == 0) | (b == 0), F(0), a * b).astype(F)}
OP3 = {'v_fma_f32': fma, 'v_mad_f32': lambda a, b, c: a * b + c, 'v_min3_f32': lambda a, b, c: mn(mn(a, b), c), 'v_max3_f32': lambda a, b, c: mx(mx(a, b), c), 'v_med3_f32': med}
OP1 = {'v_trunc_f32': np.trunc, 'v_ceil_f32': np.ceil, 'v_floor_f32': np.floor, 'v_rndne_f32': np.rint, 'v_mov_b32': lambda a: a, 'v_fract_f32': lambda a: np.where(np.isinf(a), F(np.nan), np.minimum(a - np.floor(a), fb(0x3f7fffff))).astype(F)}
den = lambda f: (f != 0) & (np.abs(f) <= fb(0x00800000))
class Fl:
    def __init__(self, r, inp, wave, ops):
        self.r = r; self.w = wave; self.asm = []; self.v = {10 + i: fb(inp[:wave, i]) for i in range(8)}; self.t = {10 + i: den(self.v[10 + i]) for i in range(8)}; self.sg = {16 + i: fb(np.uint32(inp[0, i])) for i in range(8)}; self.n = 20; self.ops = []; self.ty = {}
        for _ in range(ops): self.step()
    def src(self, used, mods=True):
        r = self.r; k = r.random()
        if not used and k < .33: b = r.choice(FI); t, x, tt = hex(b), np.full(self.w, fb(b), F), np.zeros(self.w, bool); tt |= den(x)
        elif not used and k < .42: g = r.choice(list(self.sg)); t, x = f's{g}', np.full(self.w, self.sg[g], F); tt = den(x)
        else: ks = [q for q in self.v if self.ty.get(q) != 'i']; q = r.choice(ks[-5:]) if r.random() < .7 else r.choice(ks); t, x, tt = f'v{q}', self.v[q], self.t[q]; used = used
        lit = not t.startswith('v')
        if mods and not t.startswith('0x'):
            if r.random() < .2: t, x = f'|{t}|', np.abs(x)
            if r.random() < .25: t, x = f'-{t}', -x
        return t, x, tt, used or lit
    def put(self, text, x, t, ty='f'):
        self.n += 1; self.asm.append(text.replace('$', f'v{self.n}')); self.v[self.n] = np.asarray(x); self.t[self.n] = t; self.ty[self.n] = ty; self.ops.append(self.n)
    def step(self):
        r = self.r; k = r.random()
        if k < .78:
            c = 2 if k < .42 else 3 if k < .62 else 1; T_ = {1: OP1, 2: OP2, 3: OP3}[c]; n = r.choice(list(T_)); u_ = False; s_ = []
            m = n != 'v_mov_b32'
            for _ in range(c): a = self.src(u_, m); u_ = a[3]; s_.append(a)
            X = [a[1] for a in s_]; x = np.asarray(T_[n](*X), dtype=F); t = np.any([a[2] for a in s_], axis=0)
            if 'min' in n or 'max' in n or 'med' in n: t = t | zz(*X)
            if n in ('v_mad_f32',): t = t | den(np.asarray(X[0] * X[1], dtype=F))
            sfx = ''
            if m and r.random() < .15 and not den(x).any(): w = r.choice([(2, 'mul:2'), (4, 'mul:4'), (.5, 'div:2')]); t = t | den(x) | (x == 0); x = (x * F(w[0])).astype(F); sfx = ' ' + w[1]
            if m and r.random() < .18: t = t | den(x) | ((x == 0) & np.signbit(x)); x = np.where(np.isnan(x), F(0), np.clip(x, F(0), F(1))).astype(F); sfx = ' clamp' + sfx
            e = '_e64' if m else ''
            self.put(f'{n}{e} $, ' + ', '.join(a[0] for a in s_) + sfx, x, t | den(x))
        elif k < .90:
            c = r.choice(['lt', 'eq', 'le', 'gt', 'lg', 'ge', 'o', 'u', 'nge', 'nlg', 'ngt', 'nle', 'neq', 'nlt']); a = self.src(False); b = self.src(a[3]); x, y = a[1], b[1]; un = np.isnan(x) | np.isnan(y)
            f = {'lt': x < y, 'eq': x == y, 'le': x <= y, 'gt': x > y, 'lg': (x != y) & ~un, 'ge': x >= y, 'o': ~un, 'u': un, 'nge': ~(x >= y), 'nlg': ~((x != y) & ~un), 'ngt': ~(x > y), 'nle': ~(x <= y), 'neq': ~(x == y), 'nlt': ~(x < y)}[c]; cc = 'vcc_lo' if self.w == 32 else 'vcc'
            self.asm.append(f'v_cmp_{c}_f32_e64 {cc}, {a[0]}, {b[0]}'); p = self.src(False, False); q = self.src(p[3], False); self.put(f'v_cndmask_b32_e64 $, {p[0]}, {q[0]}, {cc}', np.where(f, q[1], p[1]).astype(F), a[2] | b[2] | p[2] | q[2])
        else:
            n = r.choice(['v_cvt_i32_f32', 'v_cvt_u32_f32', 'v_cvt_flr_i32_f32']); a = self.src(False); x = np.nan_to_num(np.asarray(a[1], dtype=np.float64), nan=0.0, posinf=1e30, neginf=-1e30); x = np.floor(x) if 'flr' in n else np.trunc(x); lo, hi = (0, M) if 'u32' in n else (-(1 << 31), (1 << 31) - 1)
            i = np.array([int(min(max(v, lo), hi)) & M for v in x.tolist()], dtype=np.int64); self.put(f'{n}_e64 $, {a[0]}', i, a[2] | (np.isnan(a[1]) if 'flr' in n else False), 'i')
    def text(self, outs):
        return ['v_lshlrev_b32 v1, 5, v0', 'v_lshlrev_b32 v2, 8, v0'] + [f'buffer_load_dword v{10 + i}, v1, s[0:3], 0 offen offset:{4 * i}' for i in range(8)] + ['s_buffer_load_dwordx8 s[16:23], s[0:3], 0x0', 's_waitcnt 0'] + self.asm + [f'buffer_store_dword v{d}, v2, s[4:7], 0 offen offset:{4 * i}' for i, d in enumerate(outs)] + ['s_endpgm']
if __name__ == '__main__':
    binary, seed, count, icd, ops = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]); r = random.Random(seed); t0 = time.time()
    inp = np.array([[r.choice(FI) if r.random() < .5 else int(bf(F(r.uniform(-9, 9)))) if r.random() < .6 else int(bf(F(r.uniform(-1, 1) * 2.0 ** r.randint(-40, 40)))) for _ in range(8)] for _ in range(64)], dtype=np.int64)
    P = [Fl(r, inp, r.choice([32, 64]), ops) for _ in range(count)]; res, pr = run(binary, inp, [(p.w, p.text(p.ops[-60:])) for p in P], f'fl{os.getpid()}', env(icd)); g = collections.defaultdict(list); seen = used = 0; err = collections.Counter()
    for n, (p, (st, msg, got)) in enumerate(zip(P, res)):
        if st: err[re.sub(r'\d+', '#', msg)[:150]] += 1; continue
        for i, d in enumerate(p.ops[-60:]):
            w = got[:p.w, i]; seen += p.w; ok = ~p.t[d]; used += int(ok.sum())
            if p.ty[d] == 'i': bad = ok & (w != p.v[d])
            else: f = fb(w); bad = ok & ~((np.isnan(f) & np.isnan(p.v[d])) | (w == bf(p.v[d])))
            if bad.any(): l = int(np.flatnonzero(bad)[0]); a = [x for x in p.asm if re.search(rf' v{d},', x)][0]; g[a.split()[0]].append((n, p.w, a, l, hex(int(w[l])), hex(int(bf(p.v[d])[l]) if p.ty[d] == 'f' else int(p.v[d][l])), {q: hex(int(bf(p.v[int(q[1:])])[l])) for q in re.findall(r'v\d+', a)[1:] if p.ty.get(int(q[1:])) != 'i'})); break
    print(f'float seed={seed}: programs {len(res)} refused {sum(err.values())} values compared {used} of {seen}; programs with a difference {sum(map(len, g.values()))} in {time.time() - t0:.0f}s', dict(err))
    for k, v in sorted(g.items(), key=lambda x: -len(x[1]))[:10]: print('  ', len(v), k, v[0])
    for x in ('in', 'out'): os.unlink(f'{S}/fz/fl{os.getpid()}.{x}')
