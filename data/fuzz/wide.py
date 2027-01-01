"""64-bit, 16-bit and lane-crossing operations, straight-line, exact model."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import *
Q = (1 << 64) - 1
t64 = lambda v: v - (1 << 64) if v >> 63 else v
def rows(f, *a): return [f(*[int(x) for x in t]) for t in zip(*a)]
def wqm(v, n=64): return sum(0xf << i for i in range(0, n, 4) if v >> i & 0xf)
def ffb64(v): return M if v == 0 else 64 - v.bit_length()
class Wide(Prog):
    def __init__(self, rng, inputs, wave, ops): self.p64 = []; super().__init__(rng, inputs, wave, ops, ['w'] * 3 + ['v2', 'v3', 'cmp', 's2'])
    def step(self):
        r = self.r
        if r.random() < .3: return super().step()
        k = r.choice(['s64', 's64', 's641', 'sbfe64', 'scmp64', 'v64', 'v64', 'mad64', 'cmp64', 'v16', 'v16', 'cmp16', 'dpp8', 'dpp16', 'dpp16', 'perml', 'cvt', 'ubyte', 'pack', 'bitset', 'opsel', 'pkmad'])
        getattr(self, 'do_' + k)()
    def v64(self):
        if self.p64 and self.r.random() < .6: n = self.r.choice(self.p64[-4:])
        else:
            a, b = self.vr(), self.vr(); n = self.newv()
            if n % 2 == 0: n = self.newv()
            self.newv(); self.asm += [f'v_mov_b32 v{n}, v{a}', f'v_mov_b32 v{n + 1}, v{b}']; self.v[n] = self.v[a]; self.v[n + 1] = self.v[b]; self.p64.append(n)
        return f'v[{n}:{n + 1}]', rows(lambda lo, hi: hi << 32 | lo, self.v[n], self.v[n + 1])
    def out64(self, text, vals):
        n = self.newv(); self.newv(); self.asm.append(text.replace('$', f'v[{n}:{n + 1}]')); self.v[n] = np.array([x & M for x in vals], dtype=np.int64); self.v[n + 1] = np.array([x >> 32 & M for x in vals], dtype=np.int64); self.ops += [n, n + 1]; self.p64.append(n)
    def s64(self):
        ks = [k for k in self.sg if k % 2 == 0 and k + 1 in self.sg]; n = self.r.choice(ks[-5:]); return f's[{n}:{n + 1}]', self.sg[n + 1] << 32 | self.sg[n]
    def news64(self):
        n = self.news()
        if n % 2 or n + 1 > 95: n = self.news()
        if n % 2 or n + 1 > 95: n = self.news()
        self.ns = n + 1; return n
    def puts64(self, text, v): n = self.news64(); self.asm.append(text.replace('$', f's[{n}:{n + 1}]')); self.sg.pop(n, None); self.sg.pop(n + 1, None); self.sg[n] = v & M; self.sg[n + 1] = v >> 32 & M; self.flush(n); self.flush(n + 1)
    def puts32(self, text, v): n = self.news(); self.asm.append(text.replace('$', f's{n}')); self.sg.pop(n, None); self.sg[n] = v & M; self.flush(n)
    def flush(self, n):
        if self.r.random() < .5: self.emit(f'v_mov_b32 $, s{n}', self.full(self.sg[n]))
    def do_s64(self):
        r = self.r; (a, x), (b, y) = self.s64(), self.s64(); c, n, _ = self.ssrc(); k = r.randrange(5)
        if k < 2:
            f = r.choice(['and', 'or', 'xor', 'andn2', 'orn2', 'nand', 'nor', 'xnor']); v = {'and': x & y, 'or': x | y, 'xor': x ^ y, 'andn2': x & ~y, 'orn2': x | ~y, 'nand': ~(x & y), 'nor': ~(x | y), 'xnor': ~(x ^ y)}[f] & Q; self.scc = int(v != 0); self.puts64(f's_{f}_b64 $, {a}, {b}', v)
        elif k < 4:
            f = r.choice(['lshl_b64', 'lshr_b64', 'ashr_i64']); h = n & 63; v = {'lshl_b64': x << h, 'lshr_b64': x >> h, 'ashr_i64': t64(x) >> h}[f] & Q; self.scc = int(v != 0); self.puts64(f's_{f} $, {a}, {c}', v)
        elif self.scc is not None and r.random() < .5: self.puts64(f's_cselect_b64 $, {a}, {b}', x if self.scc else y)
        else: o = r.randrange(64); self.puts64(f's_bfm_b64 $, {c}, {o}', ((1 << (n & 63)) - 1) << o & Q)
    def do_s641(self):
        r = self.r; a, x = self.s64(); f = r.choice(['mov', 'not', 'brev', 'wqm', 'bcnt1', 'bcnt0', 'ff1', 'ff0', 'flbit', 'quad'])
        if f == 'mov': self.puts64(f's_mov_b64 $, {a}', x)
        elif f == 'not': self.scc = int(x != Q); self.puts64(f's_not_b64 $, {a}', x ^ Q)
        elif f == 'brev': self.puts64(f's_brev_b64 $, {a}', int(f'{x:064b}'[::-1], 2))
        elif f == 'wqm': self.scc = int(x != 0); self.puts64(f's_wqm_b64 $, {a}', wqm(x))
        elif f == 'quad': v = sum(1 << i // 4 for i in range(0, 64, 4) if x >> i & 15); self.scc = int(v != 0); self.puts64(f's_quadmask_b64 $, {a}', v)
        elif f in ('bcnt1', 'bcnt0'): v = bin(x).count('1'); v = v if f == 'bcnt1' else 64 - v; self.scc = int(v != 0); self.puts32(f's_{f}_i32_b64 $, {a}', v)
        elif f == 'flbit': self.puts32(f's_flbit_i32_b64 $, {a}', ffb64(x))
        else: self.puts32(f's_{f}_i32_b64 $, {a}', ffbl(x if f == 'ff1' else x ^ Q))
    def do_sbfe64(self):
        r = self.r; a, x = self.s64(); o, w = r.randrange(64), r.randrange(65); i = r.random() < .5
        if i: t = t64(x) >> o & (1 << w) - 1; t = (t - (1 << w) if w and t >> (w - 1) else t) & Q
        else: t = x >> o & (1 << w) - 1
        self.scc = int(t != 0); self.puts64(f's_bfe_{"i" if i else "u"}64 $, {a}, {hex(w << 16 | o)}', t)
    def do_scmp64(self):
        (a, x), (b, y) = self.s64(), self.s64(); e = self.r.random() < .5; self.asm.append(f's_cmp_{"eq" if e else "lg"}_u64 {a}, {b}'); self.scc = int((x == y) == e); self.puts32('s_cselect_b32 $, 1, 0', self.scc)
    def do_bitset(self):
        c, n, _ = self.ssrc(); k = self.r.randrange(2); d = self.news(); g = self.r.choice(list(self.sg)[-8:]); x = self.sg[g]; self.asm += [f's_mov_b32 s{d}, s{g}', f's_bitset{k}_b32 s{d}, {c}']; self.sg.pop(d, None); self.sg[d] = x | 1 << (n & 31) if k else x & ~(1 << (n & 31)) & M; self.flush(d)
    def do_v64(self):
        r = self.r; a, x = self.v64(); (b, n), = self.srcs(1); f = r.choice(['v_lshlrev_b64', 'v_lshrrev_b64', 'v_ashrrev_i64'])
        self.out64(f'{f} $, {b}, {a}', rows(lambda v, h: {'v_lshlrev_b64': v << (h & 63), 'v_lshrrev_b64': v >> (h & 63), 'v_ashrrev_i64': t64(v) >> (h & 63)}[f] & Q, x, n))
    def do_mad64(self):
        r = self.r; c, z = self.v64(); (a, x), (b, y) = self.srcs(2); i = r.random() < .5; cc = 'vcc_lo' if self.wave == 32 else 'vcc'
        g = (lambda p, q, w: (tos(p) * tos(q) + w) & Q) if i else (lambda p, q, w: (p * q + w) & Q); self.out64(f'v_mad_{"i64_i32" if i else "u64_u32"} $, {cc}, {a}, {b}, {c}', rows(g, x, y, z))
        if not i: self.emit(f'v_cndmask_b32 $, 0, 1, {cc}', rows(lambda p, q, w: int(p * q + w > Q), x, y, z))
    def sel(self, cond): cc = 'vcc_lo' if self.wave == 32 else 'vcc'; self.emit(f'v_cndmask_b32 $, 0, 1, {cc}', np.array(cond, dtype=np.int64))
    def do_cmp64(self):
        (a, x), (b, y) = self.v64(), self.v64(); i = self.r.random() < .5; c = self.r.choice(list(CMP)); self.asm.append(f'v_cmp_{c}_{"i" if i else "u"}64 {"vcc_lo" if self.wave == 32 else "vcc"}, {a}, {b}'); import operator as O
        f = {'lt': O.lt, 'eq': O.eq, 'le': O.le, 'gt': O.gt, 'ne': O.ne, 'ge': O.ge}[c]; self.sel(rows(lambda p, q: int(f(t64(p), t64(q)) if i else f(p, q)), x, y))
    def low(self, text, val): self.asm.append(text.replace('$', 'v3')); self.emit('v_and_b32 $, 0xffff, v3', np.asarray(val) & 0xffff)
    V16 = {'v_add_nc_u16': lambda a, b: a + b, 'v_sub_nc_u16': lambda a, b: a - b, 'v_mul_lo_u16': lambda a, b: a * b, 'v_lshlrev_b16': lambda a, b: b << (a & 15), 'v_lshrrev_b16': lambda a, b: b >> (a & 15), 'v_ashrrev_i16': lambda a, b: sx(b, 16) >> (a & 15),
           'v_max_u16': np.maximum, 'v_min_u16': np.minimum, 'v_max_i16': lambda a, b: np.maximum(sx(a, 16), sx(b, 16)), 'v_min_i16': lambda a, b: np.minimum(sx(a, 16), sx(b, 16))}
    def do_v16(self):
        r = self.r
        if r.random() < .6: n = r.choice(list(self.V16)); a, b = self.vr(), self.vr(); self.low(f'{n} $, v{a}, v{b}', self.V16[n](self.v[a] & 0xffff, self.v[b] & 0xffff))
        else:
            a, b, c = self.vr(), self.vr(), self.vr(); x, y, z = (self.v[i] & 0xffff for i in (a, b, c)); n = r.choice(['v_mad_u16', 'v_mad_i16', 'v_min3_u16', 'v_max3_i16', 'v_med3_u16', 'v_med3_i16']); g = lambda q: sx(q, 16)
            self.low(f'{n} $, v{a}, v{b}, v{c}', {'v_mad_u16': x * y + z, 'v_mad_i16': x * y + z, 'v_min3_u16': np.minimum(np.minimum(x, y), z), 'v_max3_i16': np.maximum(np.maximum(g(x), g(y)), g(z)), 'v_med3_u16': np.median([x, y, z], axis=0).astype(np.int64), 'v_med3_i16': np.median([g(x), g(y), g(z)], axis=0).astype(np.int64)}[n])
    def do_opsel(self):
        r = self.r; n = r.choice(['v_add_nc_u16', 'v_sub_nc_u16']); a, b = self.vr(), self.vr(); p, q = r.randrange(2), r.randrange(2); self.low(f'{n} $, v{a}, v{b} op_sel:[{p},{q},0]', self.V16[n](self.v[a] >> 16 * p & 0xffff, self.v[b] >> 16 * q & 0xffff))
    def do_pkmad(self):
        r = self.r; a, b, c = self.vr(), self.vr(), self.vr(); L = [r.randrange(2) for _ in range(3)]; H = [r.randrange(2) for _ in range(3)]; g = lambda s_: [self.v[i] >> 16 * s_[j] & 0xffff for j, i in enumerate((a, b, c))]; f = lambda t: t[0] * t[1] + t[2] & 0xffff
        n = r.choice(['v_pk_mad_u16', 'v_pk_mad_i16']); self.emit(f'{n} $, v{a}, v{b}, v{c} op_sel:[{L[0]},{L[1]},{L[2]}] op_sel_hi:[{H[0]},{H[1]},{H[2]}]', f(g(L)) | f(g(H)) << 16)
    def do_cmp16(self):
        a, b = self.vr(), self.vr(); i = self.r.random() < .5; c = self.r.choice(list(CMP)); x, y = self.v[a] & 0xffff, self.v[b] & 0xffff; self.asm.append(f'v_cmp_{c}_{"i" if i else "u"}16 {"vcc_lo" if self.wave == 32 else "vcc"}, v{a}, v{b}'); self.sel(CMP[c](sx(x, 16), sx(y, 16)) if i else CMP[c](x, y))
    def do_dpp8(self):
        a = self.vr(); s_ = [self.r.randrange(8) for _ in range(8)]; x = self.v[a]; self.emit(f'v_mov_b32_dpp $, v{a} dpp8:[{",".join(map(str, s_))}]', np.array([x[l & ~7 | s_[l & 7]] for l in range(self.wave)]))
    def do_dpp16(self):
        r = self.r; a, b = self.vr(), self.vr(); k = r.choice(['quad', 'shl', 'shr', 'ror', 'mirror', 'half', 'share', 'xmask']); n = r.randrange(1, 16); q = [r.randrange(4) for _ in range(4)]; bc = r.random() < .5; rm = r.choice([15, 15, r.randrange(16)]); bm = r.choice([15, 15, r.randrange(16)])
        ctl = {'quad': f'quad_perm:[{",".join(map(str, q))}]', 'shl': f'row_shl:{n}', 'shr': f'row_shr:{n}', 'ror': f'row_ror:{n}', 'mirror': 'row_mirror', 'half': 'row_half_mirror', 'share': f'row_share:{n}', 'xmask': f'row_xmask:{n}'}[k]
        src = [{'quad': l & ~3 | q[l & 3], 'shl': l + n if (l & 15) + n < 16 else -1, 'shr': l - n if (l & 15) >= n else -1, 'ror': l & ~15 | (l - n) & 15, 'mirror': l & ~15 | 15 - (l & 15), 'half': l & ~7 | 7 - (l & 7), 'share': l & ~15 | n, 'xmask': l ^ n}[k] for l in range(self.wave)]
        d = self.newv(); op = r.choice(['v_mov_b32', 'v_add_nc_u32', 'v_xor_b32']); x, y = self.v[a], self.v[b]; old = self.v[b]; self.asm.append(f'v_mov_b32 v{d}, v{b}'); res = []
        for l in range(self.wave):
            live = rm >> (src[l] >> 4 & 3) & 1 if False else 1
            en = (rm >> (l >> 4 & 3) & 1) and (bm >> (l >> 2 & 3) & 1)
            m = src[l] >= 0
            if not en or not m and not bc: res.append(int(old[l])); continue
            s0 = int(x[src[l]]) if m and en else 0
            res.append({'v_mov_b32': s0, 'v_add_nc_u32': s0 + int(y[l]), 'v_xor_b32': s0 ^ int(y[l])}[op] & M)
        self.asm.append(f'{op}_dpp v{d}, v{a}{"" if op == "v_mov_b32" else f", v{b}"} {ctl} row_mask:{hex(rm)} bank_mask:{hex(bm)}{" bound_ctrl:1" if bc else ""}'); self.v[d] = np.array(res, dtype=np.int64) & M; self.ops.append(d); self.kind_dpp = True
    def do_perml(self):
        r = self.r; a = self.vr(); (p, x), (q, y) = [(f's{g}', self.sg[g]) for g in (r.choice(list(self.sg)), r.choice(list(self.sg)))]; X = r.random() < .5; sel = y << 32 | x; v = self.v[a]
        self.emit(f'v_permlane{"x" if X else ""}16_b32 $, v{a}, {p}, {q}', np.array([v[(l & ~15 ^ (16 if X else 0)) | sel >> 4 * (l & 15) & 15] for l in range(self.wave)]))
    def do_cvt(self):
        k = self.r.randrange(2); (a, x), = self.srcs(1)
        f = (lambda v: struct.unpack('<I', struct.pack('<f', np.float32(v)))[0]) if k else (lambda v: struct.unpack('<I', struct.pack('<f', np.float32(tos(v))))[0]); self.emit(f'v_cvt_f32_{"u32" if k else "i32"} $, {a}', each(f, x))
    def do_ubyte(self): k = self.r.randrange(4); (a, x), = self.srcs(1); self.emit(f'v_cvt_f32_ubyte{k} $, {a}', each(lambda v: struct.unpack('<I', struct.pack('<f', float(v >> 8 * k & 255)))[0], x))
    def do_pack(self): (a, x), (b, y) = self.srcs(2); self.emit(f'v_pack_b32_f16 $, {a}, {b}', x & 0xffff | (y & 0xffff) << 16) if False else self.emit(f'v_mad_u32_u16 $, v{self.vr()}, 0, v{self.ops[-1] if self.ops else 10}', self.v[self.ops[-1] if self.ops else 10])
