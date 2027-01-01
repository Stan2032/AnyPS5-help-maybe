"""Texture loops where each lane chooses its T#: source shapes a compiler can produce for `cond ? a : b`."""
import sys, itertools; import wf; from wf import *
class P(W):
    def cond(self, c, bit):
        self.o(f'v_and_b32 v3, {bit}, v{c}', f'v_cmp_ne_u32 {self.VC}, 0, v3'); return self.v[c] & bit != 0
    def fixed(self, n, tab, k):
        s_ = self.sr(n, 4); self.o(f's_buffer_load_dwordx{n} s[{s_}:{s_ + n - 1}], {tab}, {k * n * 4:#x}', 's_waitcnt 0'); return s_
    def resource(self, tag):
        r = self.r; kind = self.pick('kind', ['image']); n = 8 if kind == 'image' else 4; tab = 's[8:11]' if kind == 'image' else 's[12:15]'; src = self.pick('src', SHAPES); R = {'kind': kind, 'n': n, 'src': src}; d = R['d'] = self.vr(n); c = r.choice([11, 12, 15]); bit = 1 << r.randrange(3)
        def load(dst, kk):
            for i in range(0, n, 4): self.o(f'buffer_load_dwordx4 v[{dst + i}:{dst + i + 3}], v{kk}, {tab}, 0 idxen' + (f' offset:{4 * i}' if i else ''))
        full = lambda k: np.full(self.w, k, dtype=np.int64)
        if src == 'uu':        # two fixed T#s, v_cndmask
            a, b = r.sample(range(8), 2); sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); t = self.cond(c, bit)
            for i in range(n): self.o(f'v_mov_b32 v{d + i}, s{sb + i}', f'v_cndmask_b32 v{d + i}, s{sa + i}, v{d + i}, {self.VC}')
            R['key'] = np.where(t, full(b), full(a))
        elif src == 'uuu':     # three fixed T#s
            a, b, e = r.sample(range(8), 3); q = [self.fixed(n, tab, k) for k in (a, b, e)]; t = self.cond(c, bit)
            for i in range(n): self.o(f'v_mov_b32 v{d + i}, s{q[1] + i}', f'v_cndmask_b32 v{d + i}, s{q[0] + i}, v{d + i}, {self.VC}')
            u = self.cond(r.choice([11, 12, 15]), 1 << r.randrange(3, 5))
            for i in range(n): self.o(f'v_cndmask_b32 v{d + i}, v{d + i}, s{q[2] + i}, {self.VC}') if False else self.o(f'v_mov_b32 v3, s{q[2] + i}', f'v_cndmask_b32 v{d + i}, v{d + i}, v3, {self.VC}')
            R['key'] = np.where(u, full(e), np.where(t, full(b), full(a)))
        elif src in ('ifuu', 'ifuuz'):   # written under EXEC in both arms, with and without the skip branch
            a, b = r.sample(range(8), 2); sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); t = self.cond(c, bit); m = self.mk(); L1, L2 = self.lab(), self.lab(); z = src == 'ifuuz'
            self.o(f's_and_saveexec_{self.t} {m}, {self.VC}', *([f's_cbranch_execz {L1}'] if z else []), *[f'v_mov_b32 v{d + i}, s{sb + i}' for i in range(n)], f'{L1}:', f's_xor_{self.t} {self.EX}, {self.EX}, {m}', *([f's_cbranch_execz {L2}'] if z else []), *[f'v_mov_b32 v{d + i}, s{sa + i}' for i in range(n)], f'{L2}:', f's_mov_{self.t} {self.EX}, {m}')
            R['key'] = np.where(t, full(b), full(a))
        elif src == 'vu':      # a table read or a fixed fallback
            k = self.key(7); a = r.randrange(8); sa = self.fixed(n, tab, a); load(d, k); t = self.cond(c, bit)
            for i in range(n): self.o(f'v_cndmask_b32 v{d + i}, s{sa + i}, v{d + i}, {self.VC}')
            R['key'] = np.where(t, self.v[k], full(a))
        elif src == 'vv':      # two table reads
            k, k2 = self.key(7), self.key(3); a, b = self.vr(n), self.vr(n); load(a, k); load(b, k2); t = self.cond(c, bit)
            for i in range(n): self.o(f'v_cndmask_b32 v{d + i}, v{a + i}, v{b + i}, {self.VC}')
            R['key'] = np.where(t, self.v[k2], self.v[k])
        elif src == 'ifvu':    # fixed T#, overwritten by a table read in some lanes
            k = self.key(7); a = r.randrange(8); sa = self.fixed(n, tab, a); self.o(*[f'v_mov_b32 v{d + i}, s{sa + i}' for i in range(n)]); t = self.cond(c, bit); m = self.mk(); self.o(f's_and_saveexec_{self.t} {m}, {self.VC}'); load(d, k); self.o(f's_mov_{self.t} {self.EX}, {m}')
            R['key'] = np.where(t, self.v[k], full(a))
        elif src == 'kk':      # the key is chosen, then one table read
            k, k2 = self.key(7), self.key(3); t = self.cond(c, bit); q = self.vr(); self.o(f'v_cndmask_b32 v{q}, v{k}, v{k2}, {self.VC}'); load(d, q); R['key'] = np.where(t, self.v[k2], self.v[k])
        elif src == 'v': k = self.key(7); load(d, k); R['key'] = self.v[k].copy()
        R['k'] = None; return R
SHAPES = ['uu', 'uuu', 'ifuu', 'ifuuz', 'vu', 'vv', 'ifvu', 'kk', 'v']
if __name__ == '__main__':
    binary, icd, wave, seed, per = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); force = json.loads(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6][0] == '{' else {}; r = random.Random(seed); inp = inputs(r); Q = []; t0 = time.time(); shapes = force.pop('shapes', SHAPES)
    for src in shapes:
        n = 0
        while n < per:
            try: Q.append((src, P(r, inp, wave, dict({'kind': 'image', 'src': src, 'drop': 0, 'inner': 'plain', 'wrap': 'none', 'count': 1}, **force)))); n += 1
            except AssertionError: pass
    R = batch(binary, inp, [p for _, p in Q], icd, f'pk{os.getpid()}'); T = collections.defaultdict(collections.Counter); M_ = {}
    for (src, p), x in zip(Q, R):
        T[src][x[0]] += 1
        if x[0] != 'ok': M_.setdefault((src, x[0]), (p.sh, x[1][:420]))
    print(f'wave{wave} seed {seed}', f'{time.time() - t0:.0f}s')
    for src in shapes: print('  ', src, dict(T[src]))
    if '-m' in sys.argv:
        for k, v in M_.items(): print('   first', k, {q: v[0].get(q) for q in ('sel', 'cmp', 'upd', 'order')}, v[1])
    if '-j' in sys.argv: json.dump([[s_, p.sh, x] for (s_, p), x in zip(Q, R)], open(sys.argv[sys.argv.index('-j') + 1], 'w'))
    for x in ('in', 'out'): os.path.exists(f'{S}/fz/pk{os.getpid()}.{x}') and os.unlink(f'{S}/fz/pk{os.getpid()}.{x}')
