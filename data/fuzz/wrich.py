"""Waterfalls whose texel goes through random in-place operations, other lane conditions and both select arms."""
import sys; import wf; from wf import *
def use(self, R, acc, x, xv):
    r = self.r; d = self.vr(4)
    if R['kind'] == 'image': self.o(f'image_load v{d}, v[{x}:{x + 1}], s[{R["s"]}:{R["s"] + 7}] dmask:0x1 dim:SQ_RSRC_IMG_2D unorm')
    else: self.o(f'v_lshlrev_b32 v3, 2, v{x}', f'buffer_load_dword v{d}, v3, s[{R["s"]}:{R["s"] + 3}], 0 offen')
    val = np.asarray(TEX(R['key'], xv), dtype=np.int64) & M; self.put(d, val)
    for _ in range(r.randrange(1, 6)):
        k = r.randrange(9); c = r.randrange(1, 60); other = r.choice([10, 12, 13, 15]); cur = self.v[d]
        if k == 0: self.o(f'v_add_nc_u32 v{d}, {c}, v{d}'); self.put(d, cur + c)
        elif k == 1: self.o(f'v_xor_b32 v{d}, {c}, v{d}'); self.put(d, cur ^ c)
        elif k == 2: self.o(f'v_mul_lo_u32 v{d}, v{d}, v{other}'); self.put(d, cur * self.v[other])
        elif k == 3: q = r.randrange(1, 9); self.o(f'v_lshrrev_b32 v{d}, {q}, v{d}'); self.put(d, (cur & M) >> q)
        elif k == 4: self.o(f'v_sub_nc_u32 v{d}, v{other}, v{d}'); self.put(d, self.v[other] - cur)
        elif k in (5, 6):
            b = 1 << r.randrange(5); self.o(f'v_and_b32 v3, {b}, v{other}', f'v_cmp_ne_u32 {self.VC}, 0, v3'); t = self.v[other] & b != 0
            if k == 5: self.o(f'v_cndmask_b32 v{d}, v{d}, v{other}, {self.VC}'); self.put(d, np.where(t, self.v[other], cur))
            else: self.o(f'v_cndmask_b32 v{d}, {c}, v{d}, {self.VC}'); self.put(d, np.where(t, cur, c))
        elif k == 7:  # written only by some lanes, in place
            b = 1 << r.randrange(5); s_ = self.mk(); self.o(f'v_and_b32 v3, {b}, v{other}', f'v_cmp_ne_u32 {self.VC}, 0, v3', f's_and_saveexec_{self.t} {s_}, {self.VC}'); old = self.ex; self.ex = old & (self.v[other] & b != 0); self.o(f'v_add_nc_u32 v{d}, {c}, v{d}'); self.put(d, cur + c); self.ex = old; self.o(f's_mov_{self.t} {self.EX}, {s_}')
        else: self.o(f'v_max_u32 v{d}, {c}, v{d}'); self.put(d, np.maximum(cur & M, c))
    self.o(f'v_add_nc_u32 v{acc}, v{acc}, v{d}'); self.put(acc, self.v[acc] + self.v[d])
W.use = use
if __name__ == '__main__':
    binary, seed, count, icd, wave = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]); force = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}; r = random.Random(seed); inp = inputs(r); P = []
    while len(P) < count:
        try: P.append(W(r, inp, wave, force))
        except AssertionError: pass
    R = batch(binary, inp, P, icd, f'wr{os.getpid()}'); print(f'seed {seed}', dict(collections.Counter(x[0] for x in R)))
    for i, x in enumerate(R):
        if x[0] in ('wrong', 'fault', 'stop'): print('  ', i, x, P[i].sh)
