"""Random programs with control flow: an AST that is printed as assembly and interpreted by an exact model."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import *
T = {**{k: (2, f) for k, f in V2.items()}, **{k: (1, f) for k, f in V1.items()}, **{k: (2, f) for k, f in V3b.items()}, **{k: (3, f) for k, f in V3.items()}}
VP = list(range(20, 30)); SP = list(range(24, 34)); MASKS = [40, 42, 44, 46]
class Brk(Exception): pass
class Cont(Exception): pass
class St:
    def __init__(self, inp, wave):
        self.w = wave; self.v = {i: np.zeros(wave, dtype=np.int64) for i in range(64)}; self.s = {i: 0 for i in range(106)}; self.ex = np.ones(wave, bool); self.m = {k: np.zeros(wave, bool) for k in MASKS}; self.scc = 0; self.steps = 0
        self.v[0] = np.arange(wave, dtype=np.int64)
        for i in range(8): self.v[10 + i] = inp[:wave, i].astype(np.int64); self.s[16 + i] = int(inp[0, i])
    def get(self, o): return self.v[o[1]] if o[0] == 'v' else np.full(self.w, self.s[o[1]] if o[0] == 's' else o[1], dtype=np.int64)
    def one(self, o): return self.s[o[1]] if o[0] == 's' else o[1]
    def put(self, d, x): self.v[d] = np.where(self.ex, np.asarray(x, dtype=np.int64) & M, self.v[d])
def tx(o): return hex(o[1]) if o[0] == 'c' else f'{o[0]}{o[1]}'
class Flow:
    def __init__(self, r, wave, size):
        self.r = r; self.wave = wave; self.nl = 0; self.depth = 0; self.saved = 50; self.cnt = 70; self.live = []; self.ctx = []; self.dl = []
        self.a = (lambda n: f's{n}') if wave == 32 else (lambda n: f's[{n}:{n + 1}]')
        self.ty = 'b32' if wave == 32 else 'b64'; self.EX = 'exec_lo' if wave == 32 else 'exec'; self.VC = 'vcc_lo' if wave == 32 else 'vcc'
        self.init = []
        for d in VP: self.init.append(self.alu(['v_mov_b32'], d))
        for d in SP: self.init.append(('salu', 's_mov_b32', d, [r.choice([('s', r.randrange(16, 24)), ('c', self.lit())])]))
        for m in MASKS: self.init.append(self.cmp(m))
        self.body = self.block(size)
    def lit(self): return Prog.lit(self)
    def label(self): self.nl += 1; return f'L{self.nl}'
    def vs(self): return ('v', self.r.choice(VP if self.r.random() < .8 else list(range(10, 18)) + [0]))
    def ss(self): return ('s', self.r.choice((SP + self.live * 3) if self.r.random() < .8 else list(range(16, 24))))
    def any(self, used):
        k = self.r.random()
        if not used and k < .22: return ('c', self.lit())
        if not used and k < .42: return self.ss()
        return self.vs()
    def args(self, n, e32):
        o = []; used = False
        for i in range(n):
            t = self.vs() if e32 and i == n - 1 and n > 1 else self.any(used); used |= t[0] != 'v'; o.append(t)
        return o
    def alu(self, names=None, d=None):
        n = self.r.choice(names or list(T)); c = T[n][0]; return ('alu', n, d if d is not None else self.r.choice(VP), self.args(c, n in V2))
    def cmp(self, m=None):
        r = self.r; return ('cmp', r.choice(list(CMP)), r.choice(['u32', 'i32']), m if m is not None else r.choice(MASKS), self.args(2, True))
    def block(self, n):
        out = []
        while n > 0:
            k = self.r.random(); n -= 1
            inl = 'L' in self.ctx and self.ctx[len(self.ctx) - 1 - self.ctx[::-1].index('L'):].count('E') == 0
            if inl and self.r.random() < .14: k = .91
            elif self.ctx and self.ctx[-1] == 'L' and self.dl[-1] and self.r.random() < .12: k = .93
            elif self.depth < 3 and self.r.random() < .10: k = .95
            if k < .50: out.append(self.alu())
            elif k < .58: out.append(self.cmp())
            elif k < .64: out.append(('cnd', self.r.choice(VP), self.any(False), self.vs(), self.r.choice(MASKS)))
            elif k < .68: out.append(('mop', self.r.choice(['and', 'or', 'xor', 'andn2', 'orn2']), self.r.choice(MASKS), self.r.choice(MASKS), self.r.choice(MASKS + [-1])))
            elif k < .74: out.append(('rfl', self.r.choice(SP), self.vs()))
            elif k < .77: out.append(('mbc', self.r.choice(VP), self.r.choice(MASKS + [-1])))
            elif k < .80: out.append(('rl', self.r.choice(SP), self.vs(), self.r.randrange(self.wave)))
            elif k < .82: out.append(('wl', self.r.choice(VP), self.r.choice([self.ss(), ('c', self.r.randrange(65))]), self.r.randrange(self.wave)))
            elif k < .88:
                nm = self.r.choice([x for x in S2 if x not in ('s_addc_u32', 's_subb_u32', 's_cselect_b32')]); out.append(('salu', nm, self.r.choice(SP), [self.ss(), self.r.choice([self.ss(), ('c', self.lit())])]))
            elif k < .90: out.append(('scs', self.r.choice(list(SCMP)), self.r.choice(SP), [self.ss(), ('c', self.lit())], [self.ss(), self.ss()]))
            elif k < .925 and 'L' in self.ctx and self.ctx[len(self.ctx) - 1 - self.ctx[::-1].index('L'):].count('E') == 0:
                out.append((self.r.choice(['brk', 'brk', 'cont']), self.r.choice(['scc', 'vccz', 'vccnz', 'execz']), self.cmp(-2), self.r.choice(list(SCMP)), [self.ss(), self.r.choice([self.ss(), ('c', self.lit())])]))
            elif k < .94 and self.ctx and self.ctx[-1] == 'L' and self.dl[-1]: out.append(('lanebrk', self.cmp(-2)))
            elif self.depth < 3 and n > 2:
                self.depth += 1; m = self.r.randrange(2, max(3, min(n, 9) + 1)); n -= m; j = self.r.random()
                if j < .45:
                    s = self.saved; self.saved += 2; self.ctx.append('E'); c = self.cmp(-2); e = self.block(max(1, m // 2)) if self.r.random() < .5 else None; out.append(('if', s, c, self.block(m), e, self.r.random() < .7)); self.saved -= 2; self.ctx.pop()
                elif j < .65: self.ctx.append('S'); out.append(('sif', self.r.choice(list(SCMP)), [self.ss(), self.r.choice([self.ss(), ('c', self.lit())])], self.block(m), self.block(max(1, m // 2)) if self.r.random() < .6 else None)); self.ctx.pop()
                elif j < .82:
                    c = self.cnt; self.cnt += 1; self.live.append(c); self.ctx.append('L'); self.dl.append(False); out.append(('loop', c, self.r.randrange(1, 5), self.block(m))); self.live.pop(); self.ctx.pop(); self.dl.pop(); self.cnt -= 1
                else:
                    c = self.cnt; self.cnt += 1; s = self.saved; self.saved += 2; self.live.append(c); self.ctx.append('L'); self.dl.append(True); out.append(('dloop', c, s, self.vs(), self.r.randrange(1, 6), self.block(m))); self.live.pop(); self.ctx.pop(); self.dl.pop(); self.cnt -= 1; self.saved -= 2
                self.depth -= 1
        return out
    def asm(self, nodes, lab=None):
        o = []; A = self.a; t = self.ty; E = self.EX; C = self.VC
        for n in nodes:
            k = n[0]
            if k == 'alu': o.append(f'{n[1]} v{n[2]}, ' + ', '.join(map(tx, n[3])))
            elif k == 'cmp': o.append(f'v_cmp_{n[1]}_{n[2]} {C if n[3] < 0 else A(n[3])}, {tx(n[4][0])}, {tx(n[4][1])}')
            elif k == 'cnd': o.append(f'v_cndmask_b32 v{n[1]}, {tx(n[2])}, {tx(n[3])}, {A(n[4])}')
            elif k == 'mop': o.append(f's_{n[1]}_{t} {A(n[2])}, {A(n[3])}, {E if n[4] < 0 else A(n[4])}')
            elif k == 'rfl': o.append(f'v_readfirstlane_b32 s{n[1]}, {tx(n[2])}')
            elif k == 'rl': o.append(f'v_readlane_b32 s{n[1]}, {tx(n[2])}, {n[3]}')
            elif k == 'wl': o.append(f'v_writelane_b32 v{n[1]}, {tx(n[2])}, {n[3]}')
            elif k == 'mbc':
                lo, hi = (('exec_lo', 'exec_hi') if n[2] < 0 else (f's{n[2]}', f's{n[2] + 1}')); o.append(f'v_mbcnt_lo_u32_b32 v{n[1]}, {lo}, 0')
                if self.wave == 64: o.append(f'v_mbcnt_hi_u32_b32 v{n[1]}, {hi}, v{n[1]}')
            elif k == 'salu': o.append(f'{n[1]} s{n[2]}, ' + ', '.join(map(tx, n[3])))
            elif k == 'scs': o += [f'{n[1]} {tx(n[3][0])}, {tx(n[3][1])}', f's_cselect_b32 s{n[2]}, {tx(n[4][0])}, {tx(n[4][1])}']
            elif k in ('brk', 'cont'):
                t_ = lab[0 if k == 'brk' else 1]; b = {'scc': 's_cbranch_scc1', 'vccz': 's_cbranch_vccz', 'vccnz': 's_cbranch_vccnz', 'execz': 's_cbranch_execz'}[n[1]]
                o += ([f'{n[3]} {tx(n[4][0])}, {tx(n[4][1])}'] if n[1] == 'scc' else self.asm([n[2]]) if n[1] != 'execz' else []) + [f'{b} {t_}']
            elif k == 'lanebrk': o += self.asm([n[1]]) + [f's_andn2_{t} {E}, {E}, {C}']
            elif k == 'if':
                l, e = self.label(), self.label(); o += self.asm([n[2]]) + [f's_and_saveexec_{t} {A(n[1])}, {C}']
                if n[5]: o.append(f's_cbranch_execz {l}')
                o += self.asm(n[3], lab) + [f'{l}:']
                if n[4] is not None: o += [f's_andn2_{t} {E}, {A(n[1])}, {E}'] + ([f's_cbranch_execz {e}'] if n[5] else []) + self.asm(n[4], lab) + [f'{e}:']
                o.append(f's_mov_{t} {E}, {A(n[1])}')
            elif k == 'sif':
                l, e = self.label(), self.label(); o += [f'{n[1]} {tx(n[2][0])}, {tx(n[2][1])}', f's_cbranch_scc0 {l}'] + self.asm(n[3], lab)
                o += [f's_branch {e}', f'{l}:'] + self.asm(n[4], lab) + [f'{e}:'] if n[4] is not None else [f'{l}:']
            elif k == 'loop':
                l, x_, c_ = self.label(), self.label(), self.label(); o += [f's_mov_b32 s{n[1]}, 0', f'{l}:'] + self.asm(n[3], (x_, c_)) + [f'{c_}:', f's_add_u32 s{n[1]}, s{n[1]}, 1', f's_cmp_lt_u32 s{n[1]}, {n[2]}', f's_cbranch_scc1 {l}', f'{x_}:']
            elif k == 'dloop':
                l, x_, c_ = self.label(), self.label(), self.label(); o += [f's_mov_{t} {A(n[2])}, {E}', f's_mov_b32 s{n[1]}, 0', f'v_and_b32 v4, 7, {tx(n[3])}', f'v_min_u32 v{5 + n[1] - 70}, {n[4]}, v4', f'{l}:'] + self.asm(n[5], (x_, c_))
                o += [f'{c_}:', f's_add_u32 s{n[1]}, s{n[1]}, 1', f'v_cmp_lt_u32 {C}, s{n[1]}, v{5 + n[1] - 70}', f's_and_{t} {E}, {E}, {C}', f's_cbranch_execnz {l}', f'{x_}:', f's_mov_{t} {E}, {A(n[2])}']
        return o
    def run(self, st, nodes):
        for n in nodes:
            k = n[0]; st.steps += 1
            if k == 'alu': st.put(n[2], T[n[1]][1](*[st.get(x) for x in n[3]]))
            elif k == 'cmp':
                x, y = st.get(n[4][0]), st.get(n[4][1]); c = (CMP[n[1]](s(x), s(y)) if n[2] == 'i32' else CMP[n[1]](x, y)) & st.ex
                if n[3] < 0: st.vcc = c
                else: st.m[n[3]] = c
            elif k == 'cnd': st.put(n[1], np.where(st.m[n[4]], st.get(n[3]), st.get(n[2])))
            elif k == 'mop':
                a, b = st.m[n[3]], st.ex if n[4] < 0 else st.m[n[4]]; st.m[n[2]] = {'and': a & b, 'or': a | b, 'xor': a ^ b, 'andn2': a & ~b, 'orn2': a | ~b}[n[1]].copy()
            elif k == 'rfl': w = np.flatnonzero(st.ex); st.s[n[1]] = int(st.get(n[2])[w[0] if len(w) else 0])
            elif k == 'rl': st.s[n[1]] = int(st.get(n[2])[n[3]])
            elif k == 'wl': t = st.v[n[1]].copy(); t[n[3]] = st.one(n[2]); st.v[n[1]] = t
            elif k == 'mbc': b = (st.ex if n[2] < 0 else st.m[n[2]]).astype(np.int64); st.put(n[1], np.concatenate([[0], np.cumsum(b)[:-1]]))
            elif k == 'salu':
                v = [st.one(x) for x in n[3]]; st.s[n[2]] = (v[0] if n[1] == 's_mov_b32' else S2[n[1]](v[0], v[1], 0)[0]) & M
            elif k == 'scs': c = SCMP[n[1]](st.one(n[3][0]), st.one(n[3][1])); st.s[n[2]] = st.one(n[4][0 if c else 1])
            elif k in ('brk', 'cont'):
                if n[1] == 'scc': go = SCMP[n[3]](st.one(n[4][0]), st.one(n[4][1]))
                elif n[1] == 'execz': go = not st.ex.any()
                else: self.run(st, [n[2]]); go = bool(st.vcc.any()) == (n[1] == 'vccnz')
                if go: raise Brk if k == 'brk' else Cont
            elif k == 'lanebrk': self.run(st, [n[1]]); st.ex = st.ex & ~st.vcc
            elif k == 'if':
                self.run(st, [n[2]]); save = st.ex.copy(); st.ex = save & st.vcc
                if not n[5] or st.ex.any(): self.run(st, n[3])
                if n[4] is not None:
                    st.ex = save & ~st.ex
                    if not n[5] or st.ex.any(): self.run(st, n[4])
                st.ex = save
            elif k == 'sif':
                if SCMP[n[1]](st.one(n[2][0]), st.one(n[2][1])): self.run(st, n[3])
                elif n[4] is not None: self.run(st, n[4])
            elif k == 'loop':
                st.s[n[1]] = 0
                while True:
                    try: self.run(st, n[3])
                    except Brk: break
                    except Cont: pass
                    st.s[n[1]] += 1
                    if st.s[n[1]] >= n[2]: break
            elif k == 'dloop':
                save = st.ex.copy(); st.s[n[1]] = 0; st.put(4, st.get(n[3]) & 7); q = 5 + n[1] - 70; st.put(q, np.minimum(st.v[4], n[4]))
                while True:
                    try: self.run(st, n[5])
                    except Brk: break
                    except Cont: pass
                    st.s[n[1]] += 1; st.ex = st.ex & (st.s[n[1]] < st.v[q])
                    if not st.ex.any(): break
                st.ex = save
    def text(self, body=None):
        self.nl = 0; pre = ['v_lshlrev_b32 v1, 5, v0', 'v_lshlrev_b32 v2, 8, v0'] + [f'buffer_load_dword v{10 + i}, v1, s[0:3], 0 offen offset:{4 * i}' for i in range(8)] + ['s_buffer_load_dwordx8 s[16:23], s[0:3], 0x0', 's_waitcnt 0']
        b = self.asm(self.init) + self.asm(self.body if body is None else body); out = [f'buffer_store_dword v{d}, v2, s[4:7], 0 offen offset:{4 * i}' for i, d in enumerate(VP)]
        for j, d in enumerate(SP): out += [f'v_mov_b32 v3, s{d}', f'buffer_store_dword v3, v2, s[4:7], 0 offen offset:{4 * (len(VP) + j)}']
        for j, m in enumerate(MASKS): out += [f'v_cndmask_b32 v3, 0, 1, {self.a(m)}', f'buffer_store_dword v3, v2, s[4:7], 0 offen offset:{4 * (len(VP) + len(SP) + j)}']
        return pre + b + out + ['s_endpgm']
    def expect(self, inp, body=None):
        st = St(inp, self.wave); self.run(st, self.init); self.run(st, self.body if body is None else body)
        return np.stack([st.v[d] for d in VP] + [np.full(self.wave, st.s[d]) for d in SP] + [st.m[m].astype(np.int64) for m in MASKS], 1), st.steps
