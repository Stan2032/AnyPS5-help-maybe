"""Waterfalls behind LLVM-style control flow.  llvmw.py BIN TAG ICD WAVE SEED PER ['{force}']
A T# is loaded into VGPRs under some EXEC, then ifs / if-elses / loops written the way LLVM's structurizer writes them
(s_xor of a saved mask, s_or_saveexec, s_or exec at the join, an accumulated break mask), then a waterfall reads it.
place=before: every lane that reads has loaded.  place=then: lanes that skipped the load keep their OLDER T# (right answer: that one, or a refusal).
Results: ok / refused / loud (nothing written and the driver says why) / WRONG."""
import sys, os, json, re, random, collections, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wf; from wf import *
OUTERS = ['none', 'uloop', 'dloop', 'wf']; MIDS = ['none', 'if', 'ifelse', 'loop', 'ifloop']
class LW(W):
    def cond(self):
        c = self.r.choice([0, 11, 12, 15]); b = 1 << self.r.randrange(4); self.o(f'v_and_b32 v3, {b}, v{c}', f'v_cmp_ne_u32 {self.VC}, 0, v3'); return (self.v[c] & b) != 0
    def under(self, m, f): old = self.ex; self.ex = old & m; f(); self.ex = old
    def l_if(self, f):
        t, E = self.t, self.EX; m = self.cond(); s = self.mk(); L = self.lab(); self.o(f's_and_saveexec_{t} {s}, {self.VC}'); z = self.r.random() < .6
        if z: self.o(f's_cbranch_execz {L}')
        self.under(m, f); self.o(f'{L}:', f's_mov_{t} {E}, {s}' if self.sc else f's_or_{t} {E}, {E}, {s}')
    def l_ifelse(self, f, g):
        t, E = self.t, self.EX; m = self.cond(); s, u = self.mk(), self.mk(); A, B = self.lab(), self.lab(); z = self.r.random() < .6
        if self.sc:
            self.o(f's_and_saveexec_{t} {s}, {self.VC}'); self.o(f's_cbranch_execz {A}') if z else None; self.under(m, f); self.o(f'{A}:', f's_andn2_{t} {E}, {s}, {E}'); self.o(f's_cbranch_execz {B}') if z else None
            self.under(~m, g); self.o(f'{B}:', f's_mov_{t} {E}, {s}'); return
        self.o(f's_and_saveexec_{t} {s}, {self.VC}', f's_xor_{t} {s}, {E}, {s}'); self.o(f's_cbranch_execz {A}') if z else None
        self.under(m, f); self.o(f'{A}:', f's_or_saveexec_{t} {u}, {s}', f's_xor_{t} {E}, {E}, {u}'); self.o(f's_cbranch_execz {B}') if z else None
        self.under(~m, g); self.o(f'{B}:', f's_or_{t} {E}, {E}, {u}')
    def repeat(self, body):
        """emit body once, run the model until no lane is left"""
        st = self.r.getstate(); keep = None; n = 0
        while self.ex.any():
            self.r.setstate(st); save = (self.a, self.ns, self.nv, self.nl)
            if n: self.a = []
            body(); n += 1; assert n < 12
            if n == 1: keep = (self.a, self.ns, self.nv, self.nl); after = self.r.getstate(); self.ns, self.nv, self.nl = save[1:]
            else: self.a = save[0]; self.ns, self.nv, self.nl = save[1:]
        self.a, self.ns, self.nv, self.nl = keep; self.r.setstate(after)
    def l_loop(self, f, small=False):
        """divergent loop with an accumulated break mask"""
        t, E = self.t, self.EX; i, n = self.vr(), self.vr(); c = self.r.choice([0, 11, 12]); q = self.r.randrange(3); brk = self.mk(); L = self.lab(); old = self.ex
        self.o(f'v_lshrrev_b32 v{n}, {q}, v{c}', f'v_and_b32 v{n}, {1 if small else 3}, v{n}', f'v_mov_b32 v{i}, 0', f's_mov_{t} {brk}, {E if self.sc else 0}', f'{L}:'); self.put(n, self.v[c] >> q & (1 if small else 3)); self.put(i, np.zeros(self.w, dtype=np.int64))
        def once():
            f(i); self.o(f'v_add_nc_u32 v{i}, 1, v{i}', f'v_cmp_gt_u32 {self.VC}, v{i}, v{n}', *([f's_andn2_{t} {E}, {E}, {self.VC}'] if self.sc else [f's_or_{t} {brk}, {self.VC}, {brk}', f's_andn2_{t} {E}, {E}, {brk}']), f's_cbranch_execnz {L}'); self.put(i, self.v[i] + 1); self.ex = self.ex & ~(self.v[i] > self.v[n])
        self.repeat(once); self.ex = old; self.o(f's_mov_{t} {E}, {brk}' if self.sc else f's_or_{t} {E}, {E}, {brk}')
    def u_loop(self, f):
        """uniform counter loop"""
        t, E = self.t, self.EX; i = self.vr(); c = self.sr(1); n = self.r.randrange(2, 4); L = self.lab(); old = self.ex; k = [0]; self.o(f'v_mov_b32 v{i}, 0', f's_mov_b32 s{c}, 0', f'{L}:'); self.put(i, np.zeros(self.w, dtype=np.int64))
        def once():
            f(i); self.o(f'v_add_nc_u32 v{i}, 1, v{i}', f's_add_u32 s{c}, s{c}, 1', f's_cmp_lt_u32 s{c}, {n}', f's_cbranch_scc1 {L}'); self.put(i, self.v[i] + 1); k[0] += 1
            if k[0] == n: self.ex = np.zeros(self.w, dtype=bool)
        self.repeat(once); self.ex = old
    def load(self, d, i):
        s_, q, b = self.r.choice([0, 11, 12, 13]), self.r.randrange(4), 7; k = self.vr(); self.o(f'v_lshrrev_b32 v{k}, {q}, v{s_}'); x = self.v[s_] >> q
        if i is not None: self.o(f'v_add_nc_u32 v{k}, v{k}, v{i}'); x = x + self.v[i]
        self.o(f'v_and_b32 v{k}, {b}, v{k}'); [self.o(f'buffer_load_dwordx4 v[{d + j}:{d + j + 3}], v{k}, s[8:11], 0 idxen' + (f' offset:{4 * j}' if j else '')) for j in (0, 4)]
        self.tk = np.where(self.ex, x & b, self.tk)
    def alu(self): v = self.r.choice([10, 13, 16, 17]); self.o(f'v_add_nc_u32 v{self.acc}, v{self.acc}, v{v}'); self.put(self.acc, self.v[self.acc] + self.v[v])
    def build(self):
        acc = self.acc = self.vr(); x = self.nv = self.nv + self.nv % 2; self.nv += 2; self.o(f'v_mov_b32 v{acc}, 0', f'v_and_b32 v{x}, 7, v14', f'v_mov_b32 v{x + 1}, 0'); self.v[acc] = np.zeros(self.w, dtype=np.int64); xv = self.v[14] & 7; self.tk = np.full(self.w, -1)
        self.sc = self.pick('style', ['llvm', 'sc']) == 'sc'
        outer, wrap, mid, place, pre = self.pick('outer', OUTERS), self.pick('wrap', ['none', 'if']), self.pick('mid', MIDS), self.pick('place', ['before', 'before', 'then']), self.pick('pre', [0, 1]); d = self.vr(8)
        if pre or place == 'then': self.load(d, None)
        def main(i=None):
            if place == 'before': self.load(d, i); hit = self.alu
            else: hit = lambda: self.load(d, i)
            if mid == 'if': self.l_if(hit)
            elif mid == 'ifelse': self.l_ifelse(hit, self.alu) if self.r.random() < .5 else self.l_ifelse(self.alu, hit)
            elif mid == 'loop': self.l_loop(lambda _: self.alu(), True) if place == 'before' else self.l_if(hit)
            elif mid == 'ifloop': self.l_if(lambda: (hit(), self.l_loop(lambda _: self.alu(), True)))
            R = {'kind': 'image', 'n': 8, 'src': 'vload', 'd': d, 'key': self.tk.copy()}; assert (self.tk[self.ex] >= 0).all(); self.waterfall([R], lambda: self.use(R, acc, x, xv))
        def whole():
            if outer == 'none': main()
            elif outer == 'uloop': self.u_loop(main)
            elif outer == 'dloop': self.l_loop(main)
            else: Q = [self.resource(0)]; self.waterfall(Q, lambda: (self.use(Q[0], acc, x, xv), main()))
        self.l_if(whole) if wrap == 'if' else whole()
    def waterfall(self, Rs, body):
        k = {z: self.force[z] for z in ('upd', 'sel', 'cmp', 'drop', 'order') if z in self.force}; keep = self.force; self.force = dict(keep, drop=0)
        super().waterfall(Rs, body); self.force = keep
def judge(binary, inp, P, icd, tag):
    """batch, then every mismatch again on its own with the driver's messages"""
    import subprocess as sp
    R = []
    for i in range(0, len(P), 24): R += batch(binary, inp, P[i:i + 24], icd, tag)
    real = sp.run; last = {}
    def keep(*a, **k): q = real(*a, **k); last['q'] = q if 'fuzz' in str(a[0]) else last.get('q'); return q
    wf.subprocess.run = keep
    for i, x in enumerate(R):
        if x[0] in ('ok', 'refused'): continue
        y = batch(binary, inp, [P[i]], icd, tag)[0]; q = last.get('q'); t = '\n'.join(z.decode(errors='replace') if isinstance(z, bytes) else z for z in (q.stderr, q.stdout) if z) if q else ''
        hit = [l for l in t.split('\n') if re.search(r'BDA access failed|image table|InvalidDescriptor|device lost', l)]; R[i] = ('loud', hit[0][:200]) if hit and y[0] != 'ok' else ('WRONG', x[1] + ' | alone: ' + y[0] + ' ' + y[1][:80]) if y[0] != 'ok' else ('ok', 'only right alone')
    wf.subprocess.run = real
    for i, x in enumerate(R):
        if x[0] == 'WRONG':
            y = batch(binary, inp, [P[i]], '/usr/share/vulkan/icd.d/lvp_icd.json', tag)[0]; R[i] = ('renderer', 'right on Mesa 25.2.8, 8 lanes | ' + x[1]) if y[0] == 'ok' else ('WRONG', x[1] + ' | Mesa 25.2.8: ' + y[0] + ' ' + y[1][:60])
    return R
if __name__ == '__main__':
    binary, tag, icd, wave, seed, per = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:7]); force = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}; r = random.Random(seed); inp = inputs(r); P, K = [], []
    for place, outer, mid in itertools.product(['before', 'then'], OUTERS, MIDS):
        if place == 'then' and mid == 'none' or any(force.get(k, v) != v for k, v in (('place', place), ('outer', outer), ('mid', mid))): continue
        n = 0
        while n < per:
            try: P.append(LW(r, inp, wave, dict(force, place=place, outer=outer, mid=mid))); K.append((place, outer, mid)); n += 1
            except AssertionError: pass
    R = judge(binary, inp, P, icd, f'lw{os.getpid()}'); json.dump([[list(k), list(x), {a: str(b) for a, b in p.sh.items()}] for k, x, p in zip(K, R, P)], open(f'{S}/wl/llvm.{tag}.{wave}.{seed}.json', 'w')); t = collections.defaultdict(collections.Counter); [t[k].update([x[0]]) for k, x in zip(K, R)]
    print(f'{tag} wave{wave} seed {seed}', dict(collections.Counter(x[0] for x in R))); [print('  ', f'{k[0]:7}{k[1]:6}{k[2]:7}', dict(t[k])) for k in t]
