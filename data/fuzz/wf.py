"""Random per-lane texture and buffer loops (waterfalls). Each lane must read the resource its own key selects."""
import sys, os, random, time, re, collections, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import *; from fuzz import env, S
TEX = lambda k, x: 0x1000 * (k + 1) + x
class W:
    def __init__(self, r, inp, wave, force=None):
        self.r = r; self.w = wave; self.b32 = wave == 32; self.a = []; self.ns = 24; self.nv = 50; self.nl = 0; self.v = {10 + i: inp[:wave, i].astype(np.int64) for i in range(8)}; self.v[0] = np.arange(wave, dtype=np.int64); self.ex = np.ones(wave, bool); self.sh = {}; self.force = force or {}
        self.EX = 'exec_lo' if self.b32 else 'exec'; self.VC = 'vcc_lo' if self.b32 else 'vcc'; self.t = 'b32' if self.b32 else 'b64'
        self.build()
    def o(self, *l): self.a += l
    def pick(self, k, opts):
        x = self.force[k] if k in self.force else self.r.choice(opts); self.sh.setdefault(k, x); return x
    def sr(self, n, al=None):
        al = al or n; self.ns = (self.ns + al - 1) // al * al; b = self.ns; self.ns += n; assert self.ns < 104; return b
    def mk(self): b = self.sr(1 if self.b32 else 2); return f's{b}' if self.b32 else f's[{b}:{b + 1}]'
    def vr(self, n=1): b = self.nv; self.nv += n; assert self.nv < 250; return b
    def lab(self): self.nl += 1; return f'L{self.nl}'
    def put(self, d, x): old = self.v.get(d, np.zeros(self.w, dtype=np.int64)); self.v[d] = np.where(self.ex, np.asarray(x) & M, old)
    def key(self, bound):
        r = self.r; d = self.vr(); s_ = self.pick('ksrc', [0, 10, 11, 12, 13]); q = self.pick('kshift', [0, 1, 2, 3, 4]); bound = self.pick('kmask', [bound]); self.o(f'v_lshrrev_b32 v{d}, {q}, v{s_}', f'v_and_b32 v{d}, {bound}, v{d}'); self.v[d] = self.v[s_] >> q & bound; return d
    def resource(self, tag):
        kind = self.pick('kind', ['image', 'image', 'image', 'buffer']); n = 8 if kind == 'image' else 4; src = self.pick('src', ['vload'] * 6 + ['sload'] * 2 + ['select']); k = self.key(self.r.choice([3, 7])); R = {'kind': kind, 'n': n, 'src': src, 'k': k, 'key': self.v[k].copy()}
        tab = 's[8:11]' if kind == 'image' else 's[12:15]'
        def load(d, kk):
            for i in range(0, n, 4): self.o(f'buffer_load_dwordx4 v[{d + i}:{d + i + 3}], v{kk}, {tab}, 0 idxen' + (f' offset:{4 * i}' if i else ''))
        if src == 'vload': R['d'] = self.vr(n); load(R['d'], k)
        elif src == 'select':
            k2 = self.key(7); a, b = self.vr(n), self.vr(n); load(a, k); load(b, k2); R['d'] = self.vr(n); c = self.r.choice([10, 15, 16]); self.o(f'v_and_b32 v3, 1, v{c}', f'v_cmp_eq_u32 {self.VC}, 1, v3'); [self.o(f'v_cndmask_b32 v{R["d"] + i}, v{a + i}, v{b + i}, {self.VC}') for i in range(n)]; R['key'] = np.where(self.v[c] & 1 == 1, self.v[k2], self.v[k])
        return R
    def waterfall(self, Rs, body):
        r = self.r; sel = self.pick('sel', ['rfl', 'rfl', 'ff1']); cmpk = self.pick('cmp', ['x32', 'v32', 'x64', 'v64']); upd = self.pick('upd', ['xor', 'andn2rem', 'andn2ex']); sv, it, rem = self.mk(), self.mk(), self.mk(); L = self.lab(); E = self.EX; t = self.t; C = self.VC
        drop = self.pick('drop', [0] * 9 + [1]); shuf = self.pick('order', ['order', 'order', 'shuffled'])
        self.o(f's_mov_{t} {sv}, {E}', f's_mov_{t} {rem}, {E}', f'{L}:')
        if upd == 'andn2rem' and sel == 'rfl' : self.o(f's_mov_{t} {E}, {rem}')
        ln = self.sr(1); pairs = []
        if sel == 'ff1': self.o(f's_ff1_i32_{t} s{ln}, {rem if upd != "andn2ex" else E}')
        rd = (lambda s_, v: f'v_readlane_b32 s{s_}, v{v}, s{ln}') if sel == 'ff1' else (lambda s_, v: f'v_readfirstlane_b32 s{s_}, v{v}')
        for R in Rs:
            if R['src'] in ('sload', 'sreuse'): R['sk'] = self.sr(1); self.o(rd(R['sk'], R['k'])); pairs.append((R['sk'], R['k'], 1))
            else:
                R['s'] = self.sr(R['n'], 4); ds = list(range(R['n'])); [self.o(rd(R['s'] + i, R['d'] + i)) for i in ds]
                if cmpk.endswith('64'): q = [(R['s'] + i, R['d'] + i, 2) for i in range(0, R['n'] - (drop // 2 * 2 if R['n'] == 8 else 0), 2)]
                else: q = [(R['s'] + i, R['d'] + i, 1) for i in range(R['n'] - (drop if R['n'] == 8 else 0))]
                if shuf == 'shuffled': r.shuffle(q)
                pairs += q
        x = cmpk[0] == 'x'
        if x: self.o(f's_mov_{t} {it}, {E}')
        acc = None
        for s_, v, n in pairs:
            A, B = (f's{s_}', f'v{v}') if n == 1 else (f's[{s_}:{s_ + 1}]', f'v[{v}:{v + 1}]'); u_ = 'u32' if n == 1 else 'u64'
            if x: self.o(f'v_cmpx_eq_{u_} {A}, {B}')
            elif acc is None: self.o(f'v_cmp_eq_{u_} {C}, {A}, {B}'); acc = self.mk(); self.o(f's_mov_{t} {acc}, {C}') if len(pairs) > 1 else None; acc = acc if len(pairs) > 1 else C
            else: self.o(f'v_cmp_eq_{u_} {C}, {A}, {B}', f's_and_{t} {acc}, {acc}, {C}')
        if not x: self.o(f's_and_saveexec_{t} {it}, {acc}')
        for R in Rs:
            if R['src'] in ('sload', 'sreuse'):
                R['s'] = self.sr(R['n'], 4); sh = self.sr(1); self.o(f's_lshl_b32 s{sh}, s{R["sk"]}, {5 if R["n"] == 8 else 4}', f's_buffer_load_dwordx{R["n"]} s[{R["s"]}:{R["s"] + R["n"] - 1}], {"s[8:11]" if R["n"] == 8 else "s[12:15]"}, s{sh}', 's_waitcnt 0')
        body()
        if upd == 'xor': self.o(f's_xor_{t} {E}, {E}, {it}', *([f's_mov_{t} {rem}, {E}'] if sel == 'ff1' else []), f's_cbranch_execnz {L}')
        elif upd == 'andn2ex':
            if r.random() < .5: self.o(f's_andn2_{t} {E}, {it}, {E}', f's_cbranch_execnz {L}')
            else: self.o(f's_andn2_wrexec_{t} {it}, {it}' if False else f's_andn2_{t} {E}, {it}, {E}', f's_cbranch_execnz {L}')
        else: self.o(f's_mov_{t} {it if not x else ln and self.VC}, {E}' if x else f's_andn2_{t} {rem}, {rem}, {E}', *([f's_andn2_{t} {rem}, {rem}, {self.VC}', f's_mov_{t} {E}, {it}'] if x else [f's_mov_{t} {E}, {it}']), f's_cmp_lg_u32 {rem}, 0' if self.b32 else f's_cmp_lg_u64 {rem}, 0', f's_cbranch_scc1 {L}')
        self.o(f's_mov_{t} {E}, {sv}')
    def use(self, R, acc, x, xv):
        d = self.vr(4)
        if R['kind'] == 'image': op = self.r.choice(['image_load', 'image_load', 'image_load_mip']) if False else 'image_load'; self.o(f'{op} v{d}, v[{x}:{x + 1}], s[{R["s"]}:{R["s"] + 7}] dmask:0x1 dim:SQ_RSRC_IMG_2D unorm')
        else: self.o(f'v_lshlrev_b32 v3, 2, v{x}', f'buffer_load_dword v{d}, v3, s[{R["s"]}:{R["s"] + 3}], 0 offen')
        val = TEX(R['key'], xv); k = self.r.randrange(3)
        if k == 0: self.o(f'v_add_nc_u32 v{acc}, v{acc}, v{d}'); self.put(acc, self.v[acc] + val)
        elif k == 1: self.o(f'v_xor_b32 v{acc}, v{acc}, v{d}'); self.put(acc, self.v[acc] ^ val)
        else: m_ = self.r.randrange(1, 9); self.o(f'v_mul_u32_u24 v{d}, {m_}, v{d}', f'v_add_nc_u32 v{acc}, v{acc}, v{d}'); self.put(acc, self.v[acc] + val * m_)
    def iff(self, f):
        s_ = self.mk(); L = self.lab(); c = self.r.choice([0, 11, 12, 15]); b = 1 << self.r.randrange(4); self.o(f'v_and_b32 v3, {b}, v{c}', f'v_cmp_ne_u32 {self.VC}, 0, v3', f's_and_saveexec_{self.t} {s_}, {self.VC}'); z = self.r.random() < .7
        if z: self.o(f's_cbranch_execz {L}')
        old = self.ex; self.ex = old & (self.v[c] & b != 0); f(); self.ex = old; self.o(f'{L}:', f's_mov_{self.t} {self.EX}, {s_}')
    def build(self):
        acc = self.acc = self.vr(); x = self.nv = self.nv + self.nv % 2; self.nv += 2; self.o(f'v_mov_b32 v{acc}, 0', f'v_and_b32 v{x}, 7, v14', f'v_mov_b32 v{x + 1}, 0'); self.v[acc] = np.zeros(self.w, dtype=np.int64); xv = self.v[14] & 7
        wrap = self.pick('wrap', ['none', 'none', 'if', 'loop', 'ifafter']); count = self.pick('count', [1, 1, 1, 2]); inner = self.pick('inner', ['plain', 'plain', 'if', 'twice', 'nested'])
        def one():
            Rs = [self.resource(i) for i in range(count)]
            def body():
                for R in Rs:
                    if inner == 'if': self.iff(lambda: self.use(R, acc, x, xv))
                    else: self.use(R, acc, x, xv)
                    if inner == 'twice': self.use(R, acc, x, xv)
                if inner == 'nested' and not getattr(self, 'deep', 0): self.deep = 1; Q = [self.resource(9)]; self.waterfall(Q, lambda: self.use(Q[0], acc, x, xv)); self.deep = 0
            self.waterfall(Rs, body)
        if wrap == 'if': self.iff(one)
        elif wrap == 'ifafter':  # descriptors loaded before the branch, loop under it
            Rs = [self.resource(i) for i in range(count)]; self.iff(lambda: self.waterfall(Rs, lambda: [self.use(R, acc, x, xv) for R in Rs]))
        elif wrap == 'loop':
            c = self.sr(1); L = self.lab(); n = self.r.randrange(2, 4); Rs = [self.resource(i) for i in range(count)]; self.o(f's_mov_b32 s{c}, 0', f'{L}:'); base = self.ns; start = len(self.a); st = self.r.getstate(); self.waterfall(Rs, lambda: [self.use(R, acc, x, xv) for R in Rs]); code = self.a[start:]
            for _ in range(n - 1): self.r.setstate(st); save = (self.a, self.ns, self.nv, self.nl); self.a = []; self.waterfall(Rs, lambda: [self.use(R, acc, x, xv) for R in Rs]); self.a, self.ns, self.nv, self.nl = save
            self.o(f's_add_u32 s{c}, s{c}, 1', f's_cmp_lt_u32 s{c}, {n}', f's_cbranch_scc1 {L}')
        else: one()
    def text(self): return ['v_lshlrev_b32 v1, 5, v0', 'v_lshlrev_b32 v2, 8, v0'] + [f'buffer_load_dword v{10 + i}, v1, s[0:3], 0 offen offset:{4 * i}' for i in range(8)] + ['s_waitcnt 0'] + self.a + [f'buffer_store_dword v{self.acc}, v2, s[4:7], 0 offen', 's_endpgm']
def batch(binary, inp, P, icd, tag):
    tx = [(p.w, [re.sub(r'\bL(\d+)\b', rf'P{k}_\1', l) for l in p.text()]) for k, p in enumerate(P)]; res, pr = run(binary, inp, tx, tag, env(icd)); logs = {int(q.split('\n', 1)[0]): q.split('\n', 1)[1] for q in pr.stderr.decode(errors='replace').split('\n@@')[1:]}; out = []
    for k, p in enumerate(P):
        if k >= len(res): out.append(('stop', f'runner stopped rc={pr.returncode}')); continue
        st, msg, got = res[k]; f = [l for l in logs.get(k, '').split('\n') if 'image table' in l or 'buffer table' in l]
        if st: out.append(('refused', msg)); continue
        if f: out.append(('fault', f[0])); continue
        g = got[:p.w, 0]; want = p.v[p.acc] & M; bad = np.flatnonzero(g != want); out.append(('ok', '') if not len(bad) else ('wrong', f'lane {bad[0]} got {int(g[bad[0]]):#x} want {int(want[bad[0]]):#x} ({len(bad)} lanes)'))
    return out
if __name__ == '__main__':
    binary, seed, count, icd, wave = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]); force = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}; r = random.Random(seed); inp = inputs(r); P = []; t0 = time.time()
    while len(P) < count:
        try: P.append(W(r, inp, wave, force))
        except AssertionError: pass
    R = batch(binary, inp, P, icd, f'wf{os.getpid()}'); c = collections.Counter(x[0] for x in R); print(f'seed {seed} wave{wave} programs {len(P)}', dict(c), f'{time.time() - t0:.0f}s')
    for k in ('wrong', 'fault', 'refused', 'stop'):
        g = collections.defaultdict(list); [g[re.sub(r'0x[0-9a-f]+|\d+', '#', x[1])[:230]].append(i) for i, x in enumerate(R) if x[0] == k]
        for m, v in sorted(g.items(), key=lambda q: -len(q[1]))[:6]: print(f'  {k} {len(v)}: {m}\n      first {v[:5]} {P[v[0]].sh} {R[v[0]][1][:160] if k == "wrong" else ""}')
    for dim in sorted({k for p in P for k in p.sh}):
        t = collections.defaultdict(collections.Counter); [t[p.sh.get(dim)].update([x[0]]) for p, x in zip(P, R)]; print('   by', dim, {str(k): dict(v) for k, v in t.items()})
    for x in ('in', 'out'): os.unlink(f'{S}/fz/wf{os.getpid()}.{x}')
