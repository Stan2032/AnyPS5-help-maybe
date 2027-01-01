"""More texture choices: null T#s, choices under partial EXEC, scalar selects, uniform branches, fixed lanes, and T#s whose halves come from different lanes (must be right or refused, never wrong)."""
import sys; import pickf, wf; from pickf import *
class Q_(P):
    def first(self, m): return int(np.flatnonzero(m)[0]) if m.any() else 0
    def resource(self, tag):
        src = self.pick('src', SHAPES2); junk = self.pick('junk', ['none'])
        if junk != 'none':   # the registers the T# goes into already hold something else, as they do in a compiled shader
            k = self.key(7) if junk == 'load' else None; d = self.nv
            if junk == 'load': self.o(*[f'buffer_load_dwordx4 v[{d + i}:{d + i + 3}], v{k}, s[8:11], 0 idxen' + (f' offset:{4 * i}' if i else '') for i in (0, 4)], 's_waitcnt 0')
            else: self.o(*[f'v_lshlrev_b32 v{d + i}, {i + 1}, v11' for i in range(8)])
        if src in pickf.SHAPES: return super().resource(tag)
        r = self.r; n = 8; tab = 's[8:11]'; R = {'kind': 'image', 'n': n, 'src': src, 'k': None}; d = R['d'] = self.vr(n); c = r.choice([11, 12, 15]); bit = 1 << r.randrange(3); full = lambda k: np.full(self.w, k, dtype=np.int64); a, b = r.sample(range(8), 2)
        def pick(sa, sb, cc=None, bb=None):
            t = self.cond(cc or c, bb or bit)
            for i in range(n): self.o(f'v_mov_b32 v{d + i}, {f"s{sb + i}" if sb is not None else 0}', f'v_cndmask_b32 v{d + i}, {f"s{sa + i}" if sa is not None else 0}, v{d + i}, {self.VC}')
            return t
        if src in ('uz', 'zu'):    # a fixed T# or a null one
            sa = self.fixed(n, tab, a); t = pick(sa, None) if src == 'uz' else pick(None, sa); R['key'] = np.where(t, full(-1), full(a)) if src == 'uz' else np.where(t, full(a), full(-1))
        elif src == 'd0':          # only the address words are chosen
            sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); t = self.cond(c, bit); self.o(*[f'v_mov_b32 v{d + i}, s{sb + i}' for i in range(n)], *[f'v_cndmask_b32 v{d + i}, s{sa + i}, v{d + i}, {self.VC}' for i in range(2)]); R['key'] = np.where(t, full(b), full(a))
        elif src == 'u4':          # a tree of choices
            q = [self.fixed(n, tab, k) for k in r.sample(range(8), 4)]; ks = None
            ks = [None] * 4; self.a = self.a; a1, a2 = self.vr(n), self.vr(n); K = []
            for dst, (x, y), cc, bb in ((a1, (0, 1), 11, 1), (a2, (2, 3), 12, 2)):
                t = self.cond(cc, bb)
                for i in range(n): self.o(f'v_mov_b32 v{dst + i}, s{q[y] + i}', f'v_cndmask_b32 v{dst + i}, s{q[x] + i}, v{dst + i}, {self.VC}')
                K.append((t, x, y))
            t = self.cond(15, 4)
            for i in range(n): self.o(f'v_cndmask_b32 v{d + i}, v{a1 + i}, v{a2 + i}, {self.VC}')
            kk = [int(re.search(r'(0x[0-9a-f]+)$', l).group(1), 16) // 32 for l in self.a if l.startswith('s_buffer_load_dwordx8')][-4:]; f = lambda z: np.where(z[0], full(kk[z[2]]), full(kk[z[1]])); R['key'] = np.where(t, f(K[1]), f(K[0]))
        elif src == 'br':          # a uniform branch fills the VGPRs
            sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); s_ = self.sr(1); rec, wd = r.randrange(4), r.randrange(1, 8); L = self.lab(); self.o(f's_buffer_load_dword s{s_}, s[0:3], {rec * 32 + wd * 4:#x}', 's_waitcnt 0', *[f'v_mov_b32 v{d + i}, s{sa + i}' for i in range(n)], f's_bitcmp1_b32 s{s_}, 1', f's_cbranch_scc0 {L}', *[f'v_mov_b32 v{d + i}, s{sb + i}' for i in range(n)], f'{L}:'); R['key'] = full(b if int(self.inp[rec, wd]) >> 1 & 1 else a)
        elif src in ('scs', 'sc64'):   # s_cselect on "any lane"
            sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); t = self.cond(c, r.choice([1, 2, 4, 64])); R['s'] = self.sr(n, 4); self.o(f's_cmp_lg_u32 {self.VC}, 0' if self.b32 else f's_cmp_lg_u64 {self.VC}, 0'); R['direct'] = 1
            if src == 'scs': self.o(*[f's_cselect_b32 s{R["s"] + i}, s{sa + i}, s{sb + i}' for i in range(n)])
            else: self.o(*[f's_cselect_b64 s[{R["s"] + i}:{R["s"] + i + 1}], s[{sa + i}:{sa + i + 1}], s[{sb + i}:{sb + i + 1}]' for i in range(0, n, 2)])
            R['key'] = full(a if (t & self.ex).any() else b)
        elif src in ('ifg', 'ifgz', 'ift', 'iftz'):    # both halves of an if/else write registers that held older values: maths (ifg) or an earlier table T# (ift)
            z = src.endswith('z'); sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b)
            if src.startswith('ift'): k = self.key(7); self.o(*[f'buffer_load_dwordx4 v[{d + i}:{d + i + 3}], v{k}, {tab}, 0 idxen' + (f' offset:{4 * i}' if i else '') for i in (0, 4)], 's_waitcnt 0')
            else: self.o(*[f'v_lshlrev_b32 v{d + i}, {i + 1}, v{c}' for i in range(n)])
            t = self.cond(c, bit); m = self.mk(); L1, L2 = self.lab(), self.lab()
            self.o(f's_and_saveexec_{self.t} {m}, {self.VC}', *([f's_cbranch_execz {L1}'] if z else []), *[f'v_mov_b32 v{d + i}, s{sb + i}' for i in range(n)], f'{L1}:', f's_xor_{self.t} {self.EX}, {self.EX}, {m}', *([f's_cbranch_execz {L2}'] if z else []), *[f'v_mov_b32 v{d + i}, s{sa + i}' for i in range(n)], f'{L2}:', f's_mov_{self.t} {self.EX}, {m}')
            R['key'] = np.where(t, full(b), full(a))
        elif src in ('rl', 'rfl1'):    # one lane's choice for the whole wave, no loop
            sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); t = pick(sa, sb); R['s'] = self.sr(n, 4); R['direct'] = 1; on = [int(x) for x in np.flatnonzero(self.ex)] or [0]; l = r.choice(on) if src == 'rl' else self.first(self.ex)   # an inactive lane never got the choice: see rls, rlj
            self.o(*[(f'v_readlane_b32 s{R["s"] + i}, v{d + i}, {l}' if src == 'rl' else f'v_readfirstlane_b32 s{R["s"] + i}, v{d + i}') for i in range(n)]); R['key'] = full(b if t[l] else a)
        elif src in STALE:    # every lane holds an older value, some lanes then choose, and the lane read may be one that did not. s: the older value is a T#, j: maths, t: a T# each lane loaded
            sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); R['s'] = self.sr(n, 4); R['direct'] = 1; m, m2 = self.mk(), self.mk(); kd = src[-1]; old = np.full(self.w, -2, dtype=np.int64); allon = self.r.random() < .5 or kd == 't'
            if kd == 's': e = r.choice([k for k in range(8) if k not in (a, b)]); sc = self.fixed(n, tab, e); w_ = [f'v_mov_b32 v{d + i}, s{sc + i}' for i in range(n)]; old = full(e)
            elif kd == 'j': w_ = [f'v_lshlrev_b32 v{d + i}, {i + 1}, v{c}' for i in range(n)]
            else: k7 = self.key(7); w_ = [f'buffer_load_dwordx4 v[{d + i}:{d + i + 3}], v{k7}, {tab}, 0 idxen' + (f' offset:{4 * i}' if i else '') for i in (0, 4)] + ['s_waitcnt 0']
            ex = self.ex.copy(); R['allon'] = allon
            if allon and kd != 't': self.o(f's_mov_{self.t} {m}, {self.EX}', f's_mov_{self.t} {self.EX}, -1', *w_, f's_mov_{self.t} {self.EX}, {m}'); had = np.ones(self.w, bool)
            else: self.o(*w_); had = ex
            u = self.cond(r.choice([10, 13, 14]), 1 << r.randrange(3)); self.o(f's_and_saveexec_{self.t} {m2}, {self.VC}'); t = pick(sa, sb); took = u & ex; inside = src.startswith('rl') and r.random() < .5
            rd = lambda l: [(f'v_readlane_b32 s{R["s"] + i}, v{d + i}, {l}' if src.startswith('rl') else f'v_readfirstlane_b32 s{R["s"] + i}, v{d + i}') for i in range(n)]
            l = r.choice([int(x) for x in np.flatnonzero(had)] or [0]) if src.startswith('rl') else self.first(ex); self.o(*(rd(l) if inside else []), f's_mov_{self.t} {self.EX}, {m2}', *([] if inside else rd(l)))
            R['key'] = full((b if t[l] else a) if took[l] else int(old[l]) if kd != 't' else -2); R['lane'] = (l, bool(took[l])); self.sh['took'] = bool(took[l]); self.sh['inside'] = inside
        elif src in ('hzf', 'hzl', 'hzm'):   # the address words come from one lane, the rest from another
            sa, sb = self.fixed(n, tab, a), self.fixed(n, tab, b); t = pick(sa, sb); R['s'] = self.sr(n, 4); R['direct'] = 1
            if src == 'hzl': l, l2 = r.sample(range(self.w), 2); self.o(*[f'v_readlane_b32 s{R["s"] + i}, v{d + i}, {l if i < 2 else l2}' for i in range(n)])
            else:
                l = self.first(self.ex); u = self.cond(r.choice([10, 13, 14]), 1 << r.randrange(3)); m = self.mk(); lo = [f'v_readfirstlane_b32 s{R["s"] + i}, v{d + i}' for i in range(2)] if src == 'hzf' else [f'v_readlane_b32 s{R["s"] + i}, v{d + i}, {l}' for i in range(2)]
                self.o(*lo, f's_and_saveexec_{self.t} {m}, {self.VC}', *[f'v_readfirstlane_b32 s{R["s"] + i}, v{d + i}' for i in range(2, n)], f's_mov_{self.t} {self.EX}, {m}')
            R['key'] = full(b if t[l] else a)
        return R
    def waterfall(self, Rs, body): return body() if all(R.get('direct') for R in Rs) else super().waterfall(Rs, body)
def _tex(k, x): return np.where(np.asarray(k) < -1, 0xbad0000, np.where(np.asarray(k) < 0, 0, 0x1000 * (np.asarray(k) + 1) + x))   # -1: null T#, -2: no right answer, must be refused
wf.TEX = _tex; pickf.TEX = _tex
STALE = ['rls', 'rlj', 'rlt', 'rfs', 'rfj', 'rft']
NEW = ['uz', 'zu', 'd0', 'u4', 'br', 'scs', 'sc64', 'rl', 'rfl1', 'hzf', 'hzl', 'hzm', 'ifg', 'ifgz', 'ift', 'iftz']; SHAPES2 = pickf.SHAPES + NEW + STALE
if __name__ == '__main__':
    binary, icd, wave, seed, per = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); force = json.loads(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6][0] == '{' else {}; r = random.Random(seed); inp = inputs(r); Q_.inp = inp; Q = []; t0 = time.time(); shapes = force.pop('shapes', NEW)
    for src in shapes:
        n = tries = 0
        while n < per and tries < 400:
            tries += 1
            try: Q.append((src, Q_(r, inp, wave, dict({'kind': 'image', 'src': src, 'drop': 0, 'inner': 'plain', 'wrap': 'none', 'count': 1}, **force)))); n += 1
            except AssertionError: pass
    R = batch(binary, inp, [p for _, p in Q], icd, f'pt{os.getpid()}'); T = collections.defaultdict(collections.Counter); M_ = {}
    for (src, p), x in zip(Q, R):
        T[src][x[0]] += 1
        if x[0] != 'ok': M_.setdefault((src, x[0]), (p.sh, x[1][:600]))
    print(f'wave{wave} seed {seed} {force}', f'{time.time() - t0:.0f}s', 'total', dict(collections.Counter(x[0] for x in R)))
    print('  ', '; '.join(f'{src} ' + ' '.join(f'{k}={v}' for k, v in T[src].items()) for src in shapes))
    if '-m' in sys.argv:
        for k, v in M_.items(): print('   first', k, {q: v[0].get(q) for q in ('sel', 'cmp', 'upd', 'order')}, v[1])
    if '-j' in sys.argv: json.dump([[s_, p.sh, x, p.text()] for (s_, p), x in zip(Q, R)], open(sys.argv[sys.argv.index('-j') + 1], 'w'))
    for x in ('in', 'out'): os.path.exists(f'{S}/fz/pt{os.getpid()}.{x}') and os.unlink(f'{S}/fz/pt{os.getpid()}.{x}')
