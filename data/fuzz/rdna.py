"""A small interpreter for the instructions llvmw.py and wf.py emit, so that programs can be scrambled and still have a known answer.
run(lines, inputs, wave) -> dict(acc..., status).  status: ok | endless | undefined (an active lane uses a broken T#/V#)."""
import re, numpy as np
M32 = 0xffffffff
IMG, BUF = 0x10000000, 0x20000000
class Undefined(Exception): pass
class Endless(Exception): pass
REG = re.compile(r'^(v|s)(\d+)$|^(v|s)\[(\d+):(\d+)\]$')
def split(line):
    line = line.strip(); op, _, rest = line.partition(' '); args = []; cur = ''; depth = 0
    for c in rest:
        if c == '[': depth += 1
        if c == ']': depth -= 1
        if c == ',' and not depth: args.append(cur.strip()); cur = ''
        else: cur += c
    if cur.strip(): args.append(cur.strip())
    return op, args
class CPU:
    def __init__(self, inp, wave):
        self.w = wave; self.full = (1 << wave) - 1; self.s = [0] * 128; self.v = {}; self.exec = self.full; self.scc = 0; self.b = 1 if wave == 32 else 2
        for i in range(8): self.v[10 + i] = inp[:wave, i].astype(np.int64) & M32
        self.v[0] = np.arange(wave, dtype=np.int64)
        self.known = set(range(24)); self.seen = {n: np.ones(wave, dtype=bool) for n in list(range(3)) + list(range(10, 18))}
    def num(self, t):
        t = t.split()[0]; return int(t, 0)
    def rs(self, t, n=1):
        """scalar source of n dwords as an int"""
        t = t.split()[0]
        if t in ('exec_lo', 'exec'): return self.exec & ((1 << 32 * n) - 1)
        if t in ('vcc_lo', 'vcc'):
            if 106 not in self.known: raise Undefined()
            return self.s[106] | (self.s[107] << 32 if n > 1 else 0)
        m = REG.match(t)
        if m and (m[1] == 's' or m[3] == 's'):
            b = int(m[2] or m[4])
            if any(b + i not in self.known for i in range(n)): raise Undefined()
            return sum(self.s[b + i] << 32 * i for i in range(n))
        x = self.num(t); return x & ((1 << 32 * n) - 1)
    def ws(self, t, x, n=1):
        t = t.split()[0]; x &= (1 << 32 * n) - 1
        if t in ('exec_lo', 'exec'): self.exec = x & self.full; return
        b = 106 if t in ('vcc_lo', 'vcc') else int((lambda m: m[2] or m[4])(REG.match(t)))
        for i in range(n): self.s[b + i] = x >> 32 * i & M32; self.known.add(b + i)
    def vec(self, n): return self.v.setdefault(n, np.zeros(self.w, dtype=np.int64))
    def rv(self, t, n=1):
        t = t.split()[0]; m = REG.match(t)
        if m and (m[1] == 'v' or m[3] == 'v'):
            b = int(m[2] or m[4]); return [self.vec(b + i) for i in range(n)]
        x = self.rs(t, n); return [np.full(self.w, x >> 32 * i & M32, dtype=np.int64) for i in range(n)]
    def lanes(self): return np.array([self.exec >> l & 1 for l in range(self.w)], dtype=bool)
    def wv(self, n, x): self.seen[n] = self.seen.get(n, np.zeros(self.w, dtype=bool)) | self.lanes(); self.v[n] = np.where(self.lanes(), np.asarray(x, dtype=np.int64) & M32, self.vec(n))
    def mask(self, bits): return sum(1 << l for l in range(self.w) if bits[l])
    def resource(self, d, n, base):
        if all(x == 0 for x in d): return None
        k = d[0] - base
        if not 0 <= k < 8 or any(d[j] != base + 0x100 + j for j in range(1, n)): raise Undefined()
        return k
def dword(base, k, j): return base + k if j == 0 else base + 0x100 + j
def tex(k, x): return 0x1000 * (k + 1) + x
def run(lines, inp, wave, cap=6000):
    c = CPU(inp, wave); P = []; L = {}
    for l in lines:
        for q in l.split('\n'):
            q = q.strip()
            if not q: continue
            if q.endswith(':'): L[q[:-1]] = len(P)
            else: P.append(split(q))
    pc = n = 0
    while pc < len(P):
        n += 1
        if n > cap: raise Endless()
        op, a = P[pc]; pc += 1; step(c, op, a) if not op.startswith('s_cbranch') else None
        if op.startswith('s_cbranch'):
            k = op[10:]; t = {'execz': c.exec == 0, 'execnz': c.exec != 0, 'scc1': c.scc == 1, 'scc0': c.scc == 0}[k]
            if t: pc = L[a[0]]
    return c
def step(c, op, a):
    m = re.match(r'^s_(and|or|xor|andn2|orn2)_(b32|b64)$', op); f = {'and': lambda x, y: x & y, 'or': lambda x, y: x | y, 'xor': lambda x, y: x ^ y, 'andn2': lambda x, y: x & ~y, 'orn2': lambda x, y: x | ~y}
    if m: n = 1 if m[2] == 'b32' else 2; x = f[m[1]](c.rs(a[1], n), c.rs(a[2], n)) & ((1 << 32 * n) - 1); c.ws(a[0], x, n); c.scc = int(x != 0); return
    m = re.match(r'^s_(and|or|xor|andn2)_saveexec_(b32|b64)$', op)
    if m: n = 1 if m[2] == 'b32' else 2; x = c.rs(a[1], n); old = c.exec; c.ws(a[0], old, n); c.exec = f[m[1]](x, old) & c.full; c.scc = int(c.exec != 0); return
    if op in ('s_mov_b32', 's_mov_b64'): n = 1 if op.endswith('32') else 2; c.ws(a[0], c.rs(a[1], n), n); return
    if op in ('s_ff1_i32_b32', 's_ff1_i32_b64'): x = c.rs(a[1], 1 if op.endswith('b32') else 2); c.ws(a[0], M32 if x == 0 else (x & -x).bit_length() - 1); return
    if op == 's_add_u32': x = c.rs(a[1]) + c.rs(a[2]); c.ws(a[0], x); c.scc = x >> 32; return
    if op == 's_lshl_b32': x = c.rs(a[1]) << (c.rs(a[2]) & 31) & M32; c.ws(a[0], x); c.scc = int(x != 0); return
    if op == 's_cmp_lt_u32': c.scc = int(c.rs(a[0]) < c.rs(a[1])); return
    if op == 's_cmp_lg_u32': c.scc = int(c.rs(a[0]) != c.rs(a[1])); return
    if op == 's_cmp_lg_u64': c.scc = int(c.rs(a[0], 2) != c.rs(a[1], 2)); return
    if op == 's_waitcnt': return
    if op in ('v_readfirstlane_b32', 'v_readlane_b32'):
        l = ((c.exec & -c.exec).bit_length() - 1 if c.exec else 0) if 'first' in op else c.rs(a[2]) & (c.w - 1)
        if c.exec and not c.seen.get(int(a[1][1:]), np.zeros(c.w, dtype=bool))[l]: raise Undefined()
        c.ws(a[0], int(c.rv(a[1])[0][l])); return
    m = re.match(r'^v_cmp(x?)_(eq|ne|gt)_(u32|u64)$', op)
    if m:
        o = a if m[1] else a[1:]; n = 1 if m[3] == 'u32' else 2; x, y = [sum(q.astype(object) << 32 * i for i, q in enumerate(c.rv(t, n))) for t in o]; r = {'eq': x == y, 'ne': x != y, 'gt': x > y}[m[2]]; b = c.mask(np.asarray(r, dtype=bool) & c.lanes())
        if m[1]: c.exec = b
        else: c.ws(a[0], b, c.b)
        return
    if op == 'v_cndmask_b32': s = c.rs(a[3], c.b); pick = np.array([s >> l & 1 for l in range(c.w)], dtype=bool); c.wv(int(a[0][1:]), np.where(pick, c.rv(a[2])[0], c.rv(a[1])[0])); return
    two = {'v_and_b32': lambda x, y: x & y, 'v_xor_b32': lambda x, y: x ^ y, 'v_add_nc_u32': lambda x, y: x + y, 'v_lshrrev_b32': lambda x, y: y >> (x & 31), 'v_lshlrev_b32': lambda x, y: y << (x & 31), 'v_mul_u32_u24': lambda x, y: (x & 0xffffff) * (y & 0xffffff)}
    if op in two: c.wv(int(a[0][1:]), two[op](c.rv(a[1])[0], c.rv(a[2])[0])); return
    if op == 'v_mov_b32': c.wv(int(a[0][1:]), c.rv(a[1])[0]); return
    if op == 'buffer_load_dwordx4':
        b = int(REG.match(a[0])[4]); k = c.rv(a[1])[0]; base = IMG if a[2] == 's[8:11]' else BUF if a[2] == 's[12:15]' else None; off = re.search(r'offset:(\d+)', a[3]); j0 = int(off[1]) // 4 if off else 0; assert base and 'idxen' in a[3]
        for i in range(4): c.wv(b + i, [dword(base, int(x), j0 + i) if 0 <= x < 8 else 0 for x in k])
        return
    m = re.match(r'^s_buffer_load_dwordx(8|4)$', op)
    if m:
        n = int(m[1]); b = int(REG.match(a[0])[4]); base = IMG if a[1] == 's[8:11]' else BUF; k, e = divmod(c.rs(a[2]), 4 * n)
        for i in range(n): c.s[b + i] = dword(base, k, i) if k < 8 and not e else 0; c.known.add(b + i)
        return
    if op in ('image_load', 'buffer_load_dword'):
        d = int(re.match(r'v(\d+)', a[0])[1]); img = op == 'image_load'; t = re.search(r's\[(\d+):(\d+)\]', a[2]); n = 8 if img else 4; b = int(t[1]); E = c.lanes()
        if not E.any(): return
        x = c.vec(int(REG.match(a[1].split()[0])[4 if img else 2])); k = c.resource([c.s[b + i] for i in range(n)], n, IMG if img else BUF); c.wv(d, 0 if k is None else tex(k, x if img else x >> 2)); return
    raise NotImplementedError(op + ' ' + ', '.join(a))
