import numpy as np, random, struct, subprocess, sys, os, re
M = 0xffffffff
U = np.uint64
INTERESTING = [0, 1, 2, 3, 4, 5, 7, 8, 15, 16, 24, 31, 32, 33, 63, 64, 0x7f, 0x80, 0xff, 0x100, 0x7fff, 0x8000, 0xffff, 0x10000,
               0x7fffff, 0x800000, 0xffffff, 0x1000000, 0x7fffffff, 0x80000000, 0x80000001, 0xfffffffe, 0xffffffff, 0xffff0000,
               0xff00, 0xff0000, 0xff000000, 0x55555555, 0xaaaaaaaa, 0x00ff00ff, 0xff00ff00, 0x0f0f0f0f, 0xfffffff0, 0xfffffff8, 0xffffffe0, 0x3fffffff, 0xc0000000]

def u(x): return np.asarray(x, dtype=np.int64) & M
def s(x):
    x = np.asarray(x, dtype=np.int64) & M
    return np.where(x & 0x80000000, x - (1 << 32), x)
def sx(x, bits):
    x = np.asarray(x, dtype=np.int64) & ((1 << bits) - 1)
    return np.where(x >> (bits - 1) & 1, x - (1 << bits), x)
def big(x): return np.array([int(v) for v in np.atleast_1d(x)], dtype=object)
def fromobj(x): return np.array([int(v) & M for v in x], dtype=np.int64)
def each(f, *a): return np.array([f(*[int(v) for v in t]) & M for t in zip(*a)], dtype=np.int64)
def bitrev(v): return int('{:032b}'.format(v)[::-1], 2)
def ffbh(v): return M if v == 0 else 32 - v.bit_length()
def ffbl(v): return M if v == 0 else (v & -v).bit_length() - 1
def ffbhi(v):
    if v in (0, M): return M
    w = v ^ M if v >> 31 else v
    return 32 - w.bit_length()
def med3(a, b, c): return sorted((a, b, c))[1]
def tos(v): return v - (1 << 32) if v >> 31 else v
def perm(a, b, sel):
    d = (a << 32) | b; r = 0
    for i in range(4):
        k = sel >> (8 * i) & 0xff
        if k >= 13: t = 0xff
        elif k == 12: t = 0
        elif k >= 8: t = 0xff if (d >> ((k - 8) * 16 + 15)) & 1 else 0
        else: t = d >> (8 * k) & 0xff
        r |= t << (8 * i)
    return r
def lerp(a, b, c): return sum(((((a >> 8 * i & 255) + (b >> 8 * i & 255) + (c >> 8 * i & 1)) >> 1) & 255) << 8 * i for i in range(4))
def sad8(a, b, c): return c + sum(abs((a >> 8 * i & 255) - (b >> 8 * i & 255)) for i in range(4))
def bfe(a, o, w): return (a >> (o & 31)) & ((1 << (w & 31)) - 1)
def bfei(a, o, w):
    o &= 31; w &= 31
    if w == 0: return 0
    v = tos(a) >> o
    v &= (1 << w) - 1
    return v - (1 << w) if v >> (w - 1) else v

V2 = {
 'v_add_nc_u32': lambda a, b: u(a + b), 'v_sub_nc_u32': lambda a, b: u(a - b), 'v_subrev_nc_u32': lambda a, b: u(b - a),
 'v_and_b32': lambda a, b: a & b, 'v_or_b32': lambda a, b: a | b, 'v_xor_b32': lambda a, b: a ^ b, 'v_xnor_b32': lambda a, b: (a ^ b) ^ M,
 'v_lshlrev_b32': lambda a, b: u(b << (a & 31)), 'v_lshrrev_b32': lambda a, b: b >> (a & 31), 'v_ashrrev_i32': lambda a, b: u(s(b) >> (a & 31)),
 'v_min_i32': lambda a, b: u(np.minimum(s(a), s(b))), 'v_max_i32': lambda a, b: u(np.maximum(s(a), s(b))),
 'v_min_u32': lambda a, b: np.minimum(a, b), 'v_max_u32': lambda a, b: np.maximum(a, b),
 'v_mul_i32_i24': lambda a, b: u(sx(a, 24) * sx(b, 24)), 'v_mul_u32_u24': lambda a, b: u((a & 0xffffff) * (b & 0xffffff)),
 'v_mul_hi_i32_i24': lambda a, b: u((sx(a, 24) * sx(b, 24)) >> 32), 'v_mul_hi_u32_u24': lambda a, b: u(((a & 0xffffff) * (b & 0xffffff)) >> 32),
}
V1 = {'v_mov_b32': lambda a: a, 'v_not_b32': lambda a: a ^ M, 'v_bfrev_b32': lambda a: each(bitrev, a), 'v_ffbh_u32': lambda a: each(ffbh, a),
      'v_ffbl_b32': lambda a: each(ffbl, a), 'v_ffbh_i32': lambda a: each(ffbhi, a)}
V3b = {  # two-source VOP3
 'v_bfm_b32': lambda a, b: u((((1 << (a & 31)) - 1)) << (b & 31)), 'v_mul_lo_u32': lambda a, b: fromobj(big(a) * big(b)),
 'v_mul_hi_u32': lambda a, b: each(lambda x, y: x * y >> 32, a, b), 'v_mul_hi_i32': lambda a, b: each(lambda x, y: tos(x) * tos(y) >> 32, a, b),
 'v_bcnt_u32_b32': lambda a, b: each(lambda x, y: bin(x).count('1') + y, a, b),
}
V3 = {
 'v_add3_u32': lambda a, b, c: u(a + b + c), 'v_lshl_add_u32': lambda a, b, c: u(u(a << (b & 31)) + c), 'v_add_lshl_u32': lambda a, b, c: u(u(a + b) << (c & 31)),
 'v_xor3_b32': lambda a, b, c: a ^ b ^ c, 'v_or3_b32': lambda a, b, c: a | b | c, 'v_and_or_b32': lambda a, b, c: (a & b) | c,
 'v_lshl_or_b32': lambda a, b, c: u(a << (b & 31)) | c, 'v_xad_u32': lambda a, b, c: u((a ^ b) + c),
 'v_bfe_u32': lambda a, b, c: each(bfe, a, b, c), 'v_bfe_i32': lambda a, b, c: each(bfei, a, b, c), 'v_bfi_b32': lambda a, b, c: (a & b) | ((a ^ M) & c),
 'v_alignbit_b32': lambda a, b, c: each(lambda x, y, z: ((x << 32) | y) >> (z & 31), a, b, c),
 'v_alignbyte_b32': lambda a, b, c: each(lambda x, y, z: ((x << 32) | y) >> (8 * (z & 3)), a, b, c),
 'v_mad_u32_u24': lambda a, b, c: u((a & 0xffffff) * (b & 0xffffff) + c), 'v_mad_i32_i24': lambda a, b, c: u(sx(a, 24) * sx(b, 24) + c),
 'v_min3_u32': lambda a, b, c: np.minimum(np.minimum(a, b), c), 'v_max3_u32': lambda a, b, c: np.maximum(np.maximum(a, b), c), 'v_med3_u32': lambda a, b, c: each(med3, a, b, c),
 'v_min3_i32': lambda a, b, c: u(np.minimum(np.minimum(s(a), s(b)), s(c))), 'v_max3_i32': lambda a, b, c: u(np.maximum(np.maximum(s(a), s(b)), s(c))), 'v_med3_i32': lambda a, b, c: each(med3, s(a), s(b), s(c)),
 'v_sad_u32': lambda a, b, c: u(np.abs(a - b) + c), 'v_sad_u8': lambda a, b, c: each(sad8, a, b, c), 'v_perm_b32': lambda a, b, c: each(perm, a, b, c), 'v_lerp_u8': lambda a, b, c: each(lerp, a, b, c),
}
def pk(f):
    return lambda a, b: (f(a & 0xffff, b & 0xffff) & 0xffff) | ((f(a >> 16, b >> 16) & 0xffff) << 16)
s16 = lambda x: sx(x, 16)
PK = {'v_pk_add_u16': pk(lambda a, b: a + b), 'v_pk_sub_u16': pk(lambda a, b: a - b), 'v_pk_mul_lo_u16': pk(lambda a, b: a * b), 'v_pk_lshlrev_b16': pk(lambda a, b: b << (a & 15)),
      'v_pk_lshrrev_b16': pk(lambda a, b: b >> (a & 15)), 'v_pk_ashrrev_i16': pk(lambda a, b: s16(b) >> (a & 15)), 'v_pk_min_u16': pk(np.minimum), 'v_pk_max_u16': pk(np.maximum),
      'v_pk_min_i16': pk(lambda a, b: np.minimum(s16(a), s16(b))), 'v_pk_max_i16': pk(lambda a, b: np.maximum(s16(a), s16(b)))}
CMP = {'lt': np.less, 'eq': np.equal, 'le': np.less_equal, 'gt': np.greater, 'ne': np.not_equal, 'ge': np.greater_equal}
SD = {'BYTE_0': (0, 8), 'BYTE_1': (8, 8), 'BYTE_2': (16, 8), 'BYTE_3': (24, 8), 'WORD_0': (0, 16), 'WORD_1': (16, 16), 'DWORD': (0, 32)}
SDOPS = ['v_add_nc_u32', 'v_sub_nc_u32', 'v_and_b32', 'v_or_b32', 'v_xor_b32', 'v_lshlrev_b32', 'v_lshrrev_b32', 'v_ashrrev_i32', 'v_min_u32', 'v_max_i32', 'v_mul_u32_u24', 'v_mul_i32_i24']
def sdsrc(x, sel, sext):
    o, w = SD[sel]; t = (x >> o) & ((1 << w) - 1)
    return u(sx(t, w)) if sext and w < 32 else t
S2 = {  # scalar: (value, scc) from python ints
 's_add_u32': lambda a, b, c: ((a + b) & M, a + b > M), 's_sub_u32': lambda a, b, c: ((a - b) & M, b > a), 's_addc_u32': lambda a, b, c: ((a + b + c) & M, a + b + c > M), 's_subb_u32': lambda a, b, c: ((a - b - c) & M, b + c > a),
 's_and_b32': lambda a, b, c: (a & b, None), 's_or_b32': lambda a, b, c: (a | b, None), 's_xor_b32': lambda a, b, c: (a ^ b, None), 's_andn2_b32': lambda a, b, c: (a & ~b & M, None), 's_orn2_b32': lambda a, b, c: ((a | ~b) & M, None),
 's_nand_b32': lambda a, b, c: (~(a & b) & M, None), 's_nor_b32': lambda a, b, c: (~(a | b) & M, None), 's_xnor_b32': lambda a, b, c: (~(a ^ b) & M, None),
 's_lshl_b32': lambda a, b, c: (a << (b & 31) & M, None), 's_lshr_b32': lambda a, b, c: (a >> (b & 31), None), 's_ashr_i32': lambda a, b, c: (tos(a) >> (b & 31) & M, None),
 's_min_u32': lambda a, b, c: (min(a, b), a < b), 's_max_u32': lambda a, b, c: (max(a, b), a > b), 's_min_i32': lambda a, b, c: (min(tos(a), tos(b)) & M, tos(a) < tos(b)), 's_max_i32': lambda a, b, c: (max(tos(a), tos(b)) & M, tos(a) > tos(b)),
 's_mul_i32': lambda a, b, c: (a * b & M, c), 's_mul_hi_u32': lambda a, b, c: (a * b >> 32, c), 's_mul_hi_i32': lambda a, b, c: (tos(a) * tos(b) >> 32 & M, c), 's_bfm_b32': lambda a, b, c: (((1 << (a & 31)) - 1) << (b & 31) & M, c),
 's_cselect_b32': lambda a, b, c: (a if c else b, c), 's_pack_ll_b32_b16': lambda a, b, c: (a & 0xffff | (b & 0xffff) << 16, c), 's_pack_lh_b32_b16': lambda a, b, c: (a & 0xffff | (b & 0xffff0000), c), 's_pack_hh_b32_b16': lambda a, b, c: (a >> 16 | (b & 0xffff0000), c),
 's_lshl1_add_u32': lambda a, b, c: (((a << 1 & (1 << 64) - 1) + b) & M, (a << 1) + b > M), 's_lshl2_add_u32': lambda a, b, c: (((a << 2) + b) & M, (a << 2) + b > M), 's_lshl4_add_u32': lambda a, b, c: (((a << 4) + b) & M, (a << 4) + b > M),
 's_absdiff_i32': lambda a, b, c: (abs(tos((a - b) & M)) & M, None),
}
S1 = {'s_mov_b32': lambda a, c: (a, c), 's_not_b32': lambda a, c: (a ^ M, None), 's_brev_b32': lambda a, c: (bitrev(a), c), 's_bcnt1_i32_b32': lambda a, c: (bin(a).count('1'), None), 's_bcnt0_i32_b32': lambda a, c: (32 - bin(a).count('1'), None),
      's_ff1_i32_b32': lambda a, c: (ffbl(a), c), 's_ff0_i32_b32': lambda a, c: (ffbl(a ^ M), c), 's_flbit_i32_b32': lambda a, c: (ffbh(a), c), 's_flbit_i32': lambda a, c: (ffbhi(a), c), 's_sext_i32_i8': lambda a, c: (int(u(sx(a, 8))), c), 's_sext_i32_i16': lambda a, c: (int(u(sx(a, 16))), c),
      's_abs_i32': lambda a, c: (abs(tos(a)) & M, None)}
SCMP = {'s_cmp_eq_u32': lambda a, b: a == b, 's_cmp_lg_u32': lambda a, b: a != b, 's_cmp_gt_u32': lambda a, b: a > b, 's_cmp_ge_u32': lambda a, b: a >= b, 's_cmp_lt_u32': lambda a, b: a < b, 's_cmp_le_u32': lambda a, b: a <= b,
        's_cmp_gt_i32': lambda a, b: tos(a) > tos(b), 's_cmp_ge_i32': lambda a, b: tos(a) >= tos(b), 's_cmp_lt_i32': lambda a, b: tos(a) < tos(b), 's_cmp_le_i32': lambda a, b: tos(a) <= tos(b),
        's_bitcmp0_b32': lambda a, b: (a >> (b & 31) & 1) == 0, 's_bitcmp1_b32': lambda a, b: (a >> (b & 31) & 1) == 1}

class Prog:
    """Straight-line random integer program over `wave` lanes with an exact model of every result."""
    def __init__(self, rng, inputs, wave, ops, kinds=None):
        self.r = rng; self.wave = wave; self.asm = []; self.v = {}; self.sg = {}; self.scc = None; self.nv = 20; self.ns = 24; self.ops = []
        self.ones = np.zeros(wave, dtype=np.int64)
        for i in range(8): self.v[10 + i] = inputs[:wave, i].astype(np.int64)
        self.v[0] = np.arange(wave, dtype=np.int64)
        for i in range(8): self.sg[16 + i] = int(inputs[0, i])
        self.kinds = kinds or ['v2'] * 5 + ['v3'] * 5 + ['v3b', 'v1', 'v1', 'sd', 'sd', 'pk', 'cmp', 'cmp', 's2', 's2', 's2', 's1', 'scmp', 'bfe64', 'carry']
        for _ in range(ops): self.step()
    def lit(self):
        k = self.r.random()
        return self.r.choice(INTERESTING) if k < .75 else self.r.getrandbits(32) if k < .85 else 1 << self.r.randrange(32) if k < .93 else (1 << self.r.randrange(33)) - 1
    def vr(self):
        ks = list(self.v); return self.r.choice(ks[-6:]) if self.r.random() < .65 else self.r.choice(ks)
    def newv(self): self.nv += 1; return self.nv
    def full(self, x): return np.full(self.wave, x, dtype=np.int64)
    def src(self, scalar_ok=True):
        """(text, lanes) for one source; at most one scalar or literal is used per instruction by the callers."""
        k = self.r.random()
        if scalar_ok and k < .30:
            c = self.lit(); return hex(c), self.full(c), True
        if scalar_ok and k < .42:
            g = self.r.choice(list(self.sg)); return f's{g}', self.full(self.sg[g]), True
        n = self.vr(); return f'v{n}', self.v[n], False
    def srcs(self, count, vlast=False):
        """Sources with at most one literal or scalar."""
        out = []; used = False
        order = list(range(count)); self.r.shuffle(order); got = {}
        for i in order:
            t = self.src(not used and not (vlast and i == count - 1)); used |= t[2]; got[i] = t
        return [got[i][:2] for i in range(count)]
    def emit(self, text, val):
        d = self.newv(); self.asm.append(text.replace('$', f'v{d}')); self.v[d] = np.asarray(val, dtype=np.int64) & M; self.ops.append(d)
    def ssrc(self):
        if self.r.random() < .4: c = self.lit(); return hex(c), c, True
        g = self.r.choice(list(self.sg)[-8:]); return f's{g}', self.sg[g], False
    def news(self):
        self.ns += 1
        if self.ns > 95: self.ns = 25
        return self.ns
    def step(self):
        r = self.r; k = r.choice(self.kinds)
        if k == 'bits': return self.bits()
        if k == 'v2':
            n = r.choice(list(V2)); (a, x), (b, y) = self.srcs(2, True); self.emit(f'{n} $, {a}, {b}', V2[n](x, y))
        elif k == 'v1':
            n = r.choice(list(V1)); (a, x), = self.srcs(1); self.emit(f'{n} $, {a}', V1[n](x))
        elif k == 'v3b':
            n = r.choice(list(V3b)); (a, x), (b, y) = self.srcs(2); self.emit(f'{n} $, {a}, {b}', V3b[n](x, y))
        elif k == 'v3':
            n = r.choice(list(V3)); (a, x), (b, y), (c, z) = self.srcs(3); self.emit(f'{n} $, {a}, {b}, {c}', V3[n](x, y, z))
        elif k == 'pk':
            n = r.choice(list(PK)); a, b = self.vr(), self.vr(); self.emit(f'{n} $, v{a}, v{b}', PK[n](self.v[a], self.v[b]))
        elif k == 'sd':
            n = r.choice(SDOPS); a, b = self.vr(), self.vr(); p, q = r.choice(list(SD)), r.choice(list(SD)); e, f = r.random() < .3, r.random() < .3
            ds = r.choice(['DWORD', 'DWORD', 'DWORD', 'BYTE_0', 'BYTE_1', 'BYTE_2', 'BYTE_3', 'WORD_0', 'WORD_1']); un = r.choice(['UNUSED_PAD', 'UNUSED_SEXT'])
            x = V2[n](sdsrc(self.v[a], p, e), sdsrc(self.v[b], q, f)) & M
            if ds != 'DWORD':
                o, w = SD[ds]; t = x & ((1 << w) - 1); x = u((sx(t, w) if un == 'UNUSED_SEXT' else t) << o)
            A = f'sext(v{a})' if e else f'v{a}'; B = f'sext(v{b})' if f else f'v{b}'
            self.emit(f'{n}_sdwa $, {A}, {B} dst_sel:{ds} dst_unused:{un} src0_sel:{p} src1_sel:{q}', x)
        elif k == 'cmp':
            c = r.choice(list(CMP)); t = r.choice(['u32', 'i32']); (a, x), (b, y) = self.srcs(2, True); (p, m), = self.srcs(1); q = self.vr()
            cond = CMP[c](s(x), s(y)) if t == 'i32' else CMP[c](x, y)
            self.asm.append(f'v_cmp_{c}_{t} vcc{"_lo" if self.wave == 32 else ""}, {a}, {b}')
            self.emit(f'v_cndmask_b32 $, {p}, v{q}, vcc{"_lo" if self.wave == 32 else ""}', np.where(cond, self.v[q], m))
        elif k == 'carry':
            cc = 'vcc_lo' if self.wave == 32 else 'vcc'; (a, x), (b, y) = self.srcs(2, True); p, q = self.vr(), self.vr()
            if r.random() < .5:
                self.emit(f'v_add_co_u32 $, {cc}, {a}, {b}', x + y); carry = (x + y) >> 32; self.emit(f'v_add_co_ci_u32 $, {cc}, v{p}, v{q}, {cc}', self.v[p] + self.v[q] + carry)
            else:
                self.emit(f'v_sub_co_u32 $, {cc}, {a}, {b}', x - y); carry = (y > x).astype(np.int64); self.emit(f'v_sub_co_ci_u32 $, {cc}, v{p}, v{q}, {cc}', self.v[p] - self.v[q] - carry)
        elif k in ('s2', 'scmp'):
            (a, x, l), (b, y, l2) = self.ssrc(), self.ssrc()
            if l and l2: b, y = 's16', self.sg[16]
            if k == 'scmp':
                n = r.choice(list(SCMP)); self.asm.append(f'{n} {a}, {b}'); self.scc = int(SCMP[n](x, y)); return
            n = r.choice(list(S2))
            if n in ('s_addc_u32', 's_subb_u32', 's_cselect_b32') and self.scc is None: return
            v, c = S2[n](x, y, self.scc); d = self.news(); self.asm.append(f'{n} s{d}, {a}, {b}'); self.sg.pop(d, None); self.sg[d] = v; self.scc = int(v != 0) if c is None and n not in ('s_mul_i32', 's_mul_hi_u32', 's_mul_hi_i32', 's_bfm_b32', 's_pack_ll_b32_b16', 's_pack_lh_b32_b16', 's_pack_hh_b32_b16') else None if c is None else int(c)
        elif k == 's1':
            a, x, _ = self.ssrc(); n = r.choice(list(S1)); v, c = S1[n](x, self.scc); d = self.news(); self.asm.append(f'{n} s{d}, {a}'); self.sg.pop(d, None); self.sg[d] = v
            if n in ('s_not_b32', 's_bcnt1_i32_b32', 's_bcnt0_i32_b32', 's_abs_i32'): self.scc = int(v != 0)
        elif k == 'bfe64':
            g = r.choice(list(self.sg)[-8:]); o, w = r.randrange(32), r.randrange(33); i = r.random() < .5; x = self.sg[g]
            if i:
                t = tos(x) >> o
                if w < 32: t &= (1 << w) - 1; t = t - (1 << w) if w and t >> (w - 1) else t
            else: t = (x >> o) & ((1 << w) - 1)
            t &= M; d = self.news(); self.asm.append(f's_bfe_{"i32" if i else "u32"} s{d}, s{g}, {hex(w << 16 | o)}'); self.sg.pop(d, None); self.sg[d] = t; self.scc = int(t != 0)
    def near(self):
        ks = list(self.v); return self.r.choice(ks[-3:]) if self.r.random() < .8 else self.r.choice(ks)
    def mask(self):
        r = self.r; a = r.randrange(33); b = r.randrange(33); lo, hi = min(a, b), max(a, b); m = ((1 << hi) - 1) & ~((1 << lo) - 1) & M
        return r.choice([m, m, m ^ M, (1 << a) - 1 & M, 0xff << 8 * r.randrange(4), 0xffff, 0xffff0000, 1 << r.randrange(32), m])
    def bits(self):
        """One step of a mask, shift, field or select chain with constant amounts."""
        r = self.r; a = self.near(); x = self.v[a]; c = r.randrange(32) if r.random() < .9 else r.choice([32, 33, 63, 0xffffffff]); m = self.mask(); b = self.near(); y = self.v[b]; n = r.randrange(17)
        L = lambda v: hex(v)
        if n == 0: self.emit(f'v_and_b32 $, {L(m)}, v{a}', x & m)
        elif n == 1: self.emit(f'v_or_b32 $, {L(m)}, v{a}', x | m)
        elif n == 2: self.emit(f'v_xor_b32 $, {L(m)}, v{a}', x ^ m)
        elif n == 3: self.emit(f'v_lshlrev_b32 $, {L(c)}, v{a}', V2['v_lshlrev_b32'](self.full(c), x))
        elif n == 4: self.emit(f'v_lshrrev_b32 $, {L(c)}, v{a}', V2['v_lshrrev_b32'](self.full(c), x))
        elif n == 5: self.emit(f'v_ashrrev_i32 $, {L(c)}, v{a}', V2['v_ashrrev_i32'](self.full(c), x))
        elif n in (6, 7): w = r.randrange(33); k = 'v_bfe_u32' if n == 6 else 'v_bfe_i32'; o = c & 31; w = min(w, 63); self.asm.append(f'v_mov_b32 v3, {L(w)}'); self.emit(f'{k} $, v{a}, {o}, v3' if r.random() < .5 else f'{k} $, v{a}, {o}, {w if w <= 64 else 0}', V3[k](x, self.full(o), self.full(w)))
        elif n == 8: self.emit(f'v_bfi_b32 $, {L(m)}, v{a}, v{b}', V3['v_bfi_b32'](self.full(m), x, y))
        elif n == 9: self.emit(f'v_or_b32 $, v{a}, v{b}', x | y)
        elif n == 10: self.emit(f'v_and_b32 $, v{a}, v{b}', x & y)
        elif n == 11: self.emit(f'v_xor_b32 $, v{a}, v{b}', x ^ y)
        elif n == 12: self.emit(f'v_lshl_or_b32 $, v{a}, {c & 31}, v{b}', V3['v_lshl_or_b32'](x, self.full(c & 31), y))
        elif n == 13: self.emit(f'v_and_or_b32 $, v{a}, {L(m)}, v{b}', V3['v_and_or_b32'](x, self.full(m), y))
        elif n == 14:
            k = r.choice(['v_add_nc_u32', 'v_sub_nc_u32', 'v_subrev_nc_u32', 'v_mul_u32_u24', 'v_mul_i32_i24', 'v_min_u32', 'v_max_u32', 'v_min_i32', 'v_max_i32', 'v_mul_hi_u32_u24']); q = r.choice([m, c, self.lit()]); self.emit(f'{k} $, {L(q)}, v{a}', V2[k](self.full(q), x))
        elif n == 15:
            k = r.choice(list(CMP)); t = r.choice(['u32', 'i32']); q = r.choice([m, c, self.lit()]); e = self.near(); cc = 'vcc_lo' if self.wave == 32 else 'vcc'
            cond = CMP[k](s(self.full(q)), s(x)) if t == 'i32' else CMP[k](self.full(q), x); self.asm.append(f'v_cmp_{k}_{t} {cc}, {L(q)}, v{a}'); f = self.lit()
            if r.random() < .5: self.emit(f'v_cndmask_b32 $, {L(f)}, v{e}, {cc}', np.where(cond, self.v[e], self.full(f)))
            else: self.emit(f'v_cndmask_b32 $, v{b}, v{e}, {cc}', np.where(cond, self.v[e], y))
        else: q = self.lit(); self.emit(f'v_mov_b32 $, {L(q)}', self.full(q)) if r.random() < .6 else self.emit(f'v_mul_lo_u32 $, v{a}, {L(q)}', fromobj(big(x) * q))
    def text(self, limit=None, outs=None):
        """Assembly of the program; outs = registers stored, in output-word order."""
        st = 9 - 1  # 64 words * 4 bytes per lane
        pre = ['v_lshlrev_b32 v1, 5, v0', 'v_lshlrev_b32 v2, 8, v0'] + [f'buffer_load_dword v{10 + i}, v1, s[0:3], 0 offen offset:{4 * i}' for i in range(8)]
        pre += ['s_buffer_load_dwordx8 s[16:23], s[0:3], 0x0', 's_waitcnt 0']
        return pre + self.asm + [f'buffer_store_dword v{d}, v2, s[4:7], 0 offen offset:{4 * i}' for i, d in enumerate(outs)] + ['s_endpgm']

def assemble(programs):
    """Assemble many programs at once; each is followed by a marker so the listing can be cut apart."""
    src = []
    for wave, lines in programs: src += lines + ['.long 0xabcd1234']
    out = {}
    for wave in {w for w, _ in programs}:
        idx = [i for i, (w, _) in enumerate(programs) if w == wave]; text = []
        for i in idx: text += programs[i][1] + ['.long 0xabcd1234']
        obj = f'/tmp/claude-0/s/148478877255/scratchpad/fz/asm_{os.getpid()}_{wave}.o'
        p = subprocess.run(['llvm-mc-20', '-arch=amdgcn', '-mcpu=gfx1013', f'-mattr=+wavefrontsize{wave},-wavefrontsize{96 - wave}', '-filetype=obj', '-o', obj, '-'], input='\n'.join(text).encode() + b'\n', capture_output=True)
        if p.returncode: raise SystemExit(p.stderr.decode()[:700])
        o = open(obj, 'rb').read(); os.unlink(obj); shoff = struct.unpack_from('<Q', o, 40)[0]; es, n, sx_ = struct.unpack_from('<HHH', o, 58); best = None
        names = struct.unpack_from('<IIQQQQ', o, shoff + es * sx_)[4]
        for k in range(n):
            nm, ty, fl, ad, off, sz = struct.unpack_from('<IIQQQQ', o, shoff + es * k)
            if o[names + nm:].split(b'\0', 1)[0] == b'.text': best = o[off:off + sz]
        w = np.frombuffer(best, dtype='<u4'); cuts = np.flatnonzero(w == 0xabcd1234); a = 0; k = 0
        for c in cuts: out[idx[k]] = w[a:c]; a = c + 1; k += 1
        assert k == len(idx)
    return [out[i] for i in range(len(programs))]

def run(binary, inputs, programs, tag, env):
    codes = assemble(programs); f = f'/tmp/claude-0/s/148478877255/scratchpad/fz/{tag}'
    with open(f + '.in', 'wb') as h:
        h.write(struct.pack('<I', len(codes))); h.write(inputs.astype('<u4').tobytes())
        for (wave, _), c in zip(programs, codes): h.write(struct.pack('<II', wave, len(c))); h.write(c.tobytes())
    p = subprocess.run([binary, f + '.in', f + '.out'], env=env, capture_output=True, timeout=900)
    d = open(f + '.out', 'rb').read(); at = 0; res = []
    while at < len(d):
        st, ln = struct.unpack_from('<II', d, at); at += 8; msg = d[at:at + ln].decode(errors='replace').strip(); at += ln
        res.append((st, msg, np.frombuffer(d, dtype='<u4', count=4096, offset=at).reshape(64, 64).astype(np.int64))); at += 16384
    return res, p

def inputs(rng):
    a = np.zeros((64, 8), dtype=np.int64)
    for l in range(64):
        for c in range(8): a[l, c] = rng.choice(INTERESTING) if rng.random() < .5 else rng.getrandbits(32) if rng.random() < .6 else rng.randrange(64)
    return a
