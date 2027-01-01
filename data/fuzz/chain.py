"""N joins between the T# load and the waterfall, under a partial EXEC: result and recompile time.
chain.py BIN WAVE STYLE(llvm|sc) SKIP(0: no branch round the arms, 1: s_cbranch_execz) N..."""
import sys, time; import llvmw; from llvmw import *
class Chain(LW):
    def build(self):
        self.sc = self.force['style'] == 'sc'; acc = self.acc = self.vr(); x = self.nv = self.nv + self.nv % 2; self.nv += 2; self.o(f'v_mov_b32 v{acc}, 0', f'v_and_b32 v{x}, 7, v14', f'v_mov_b32 v{x + 1}, 0'); self.v[acc] = np.zeros(self.w, dtype=np.int64); xv = self.v[14] & 7; self.tk = np.full(self.w, -1); d = self.vr(8)
        skip = self.force['skip']
        self.load(d, None)
        def main():
            self.load(d, None); z = self.r.random
            for i in range(self.force['n']):
                keep = (self.ns, self.nv); self.r.random = lambda: 0.0 if skip else 1.0
                self.l_ifelse(self.alu, self.alu); self.ns, self.nv = keep
            self.r.random = z; R = {'kind': 'image', 'n': 8, 'src': 'vload', 'd': d, 'key': self.tk.copy()}; self.waterfall([R], lambda: self.use(R, acc, x, xv))
        self.l_if(main)
if __name__ == '__main__':
    binary, wave, style, skip = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]); inp = inputs(random.Random(1))
    for n in map(int, sys.argv[5:]):
        p = Chain(random.Random(7), inp, wave, {'style': style, 'skip': skip, 'n': n, 'sel': 'rfl', 'cmp': 'x32', 'upd': 'andn2rem', 'order': 'order'}); t = time.time(); y = batch(binary, inp, [p], f'{S}/mesa/lvp32l.json', f'ch{os.getpid()}')[0]; print(f'wave{wave} {style} skip={skip} joins={n}: {y[0]} {time.time() - t:.2f}s {y[1][:60]}', flush=True)
