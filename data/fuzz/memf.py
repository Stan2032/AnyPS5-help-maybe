"""Random memory instructions: LDS, buffers (raw and structured V#s of one range) and global pointers, exact byte model.
Each lane owns 64 bytes of LDS and 64 of the buffer; loads may also read another lane's bytes. Every instruction is complete before the next (waitcnt 0)."""
import collections, json, re, struct, subprocess, sys, os, random, time
import numpy as np
from gen import assemble, inputs, M
RW = 4096; LDS = 4096; REG = 64; POOL = list(range(16, 40)); MASKS = not os.environ.get('NOMASK'); D = '/tmp/claude-0/s/148478877255/scratchpad/fz/'
LD = {'u8': (1, 1), 'i8': (1, 1), 'u16': (2, 1), 'i16': (2, 1), 'b32': (4, 1), 'b64': (8, 2), 'b96': (12, 3), 'b128': (16, 4)}
BUFN = {'u8': 'ubyte', 'i8': 'sbyte', 'u16': 'ushort', 'i16': 'sshort', 'b32': 'dword', 'b64': 'dwordx2', 'b96': 'dwordx3', 'b128': 'dwordx4'}
D16N = {'u8': 'ubyte_d16', 'i8': 'sbyte_d16', 'u16': 'short_d16'}
ATOM = ['add', 'sub', 'smin', 'umin', 'smax', 'umax', 'and', 'or', 'xor', 'inc', 'dec', 'swap', 'cmpswap']
DSAT = {'add': 'add_u', 'sub': 'sub_u', 'smin': 'min_i', 'umin': 'min_u', 'smax': 'max_i', 'umax': 'max_u', 'and': 'and_b', 'or': 'or_b', 'xor': 'xor_b', 'inc': 'inc_u', 'dec': 'dec_u', 'rsub': 'rsub_u', 'swap': 'wrxchg', 'cmpswap': 'cmpst_b', 'mskor': 'mskor_b'}
def atom(op, m, d, c, bits):
    F = (1 << bits) - 1; S_ = lambda x: x - (1 << bits) if x >> (bits - 1) else x
    return {'add': (m + d) & F, 'sub': (m - d) & F, 'rsub': (d - m) & F, 'smin': m if S_(m) < S_(d) else d, 'umin': min(m, d), 'smax': m if S_(m) > S_(d) else d, 'umax': max(m, d), 'and': m & d, 'or': m | d, 'xor': m ^ d,
            'inc': 0 if m >= d else (m + 1) & F, 'dec': d if m == 0 or m > d else m - 1, 'swap': d, 'cmpswap': d if m == c else m, 'mskor': (m & ~d & F) | c}[op]
NL = iter(range(10 ** 9))
class Mem:
    def __init__(self, r, inp, rw, wave, n, only=None):
        self.r, self.w, self.a, self.log = r, wave, [], []; self.v = {}; self.rw = bytearray(rw); self.lds = bytearray(LDS); self.only = only
        w = wave; o = self.a.append; self.L = list(range(w)); self.on = self.L; self.v[0] = [l for l in self.L]
        o('v_lshlrev_b32 v1, 6, v0'); self.v[1] = [l * 64 for l in self.L]; o('v_lshlrev_b32 v2, 5, v0'); o('buffer_load_dwordx4 v[4:7], v2, s[0:3], 0 offen'); o('buffer_load_dwordx4 v[8:11], v2, s[0:3], 0 offen offset:16')
        for i in range(8): self.v[4 + i] = [int(inp[l, i]) for l in self.L]
        for i, p in enumerate(POOL):
            k = (i * 5 + 1) % 32; x = 4 + i % 8; o(f'v_alignbit_b32 v{p}, v{x}, v{x}, {k}'); self.v[p] = [((y >> k) | (y << (32 - k))) & M for y in self.v[x]]
        for q in range(4): o(f'buffer_load_dwordx4 v[12:15], v1, s[8:11], 0 offen offset:{16 * q}'); o(f'ds_write_b128 v1, v[12:15] offset:{16 * q}')
        self.lds[:64 * w] = self.rw[:64 * w]; o('s_waitcnt 0'); o('s_mov_b64 s[20:21], s[8:9]'); o('s_and_b32 s21, s21, 0xffff')
        k = 0
        while k < n:
            m = r.randrange(1, 4) if MASKS and r.random() < .35 else 0; self.enter() if m else None
            for _ in range(m or 1): self.step(); k += 1
            self.leave() if m else None
        o('v_lshlrev_b32 v2, 8, v0')
        for i, p in enumerate(POOL): o(f'buffer_store_dword v{p}, v2, s[4:7], 0 offen offset:{4 * i}')
        for q in range(4): o(f'ds_read_b128 v[12:15], v1 offset:{16 * q}'); o(f'buffer_store_dwordx4 v[12:15], v2, s[4:7], 0 offen offset:{96 + 16 * q}')
        o('s_endpgm')
    def enter(self):
        r = self.r; p, b = r.choice(POOL), r.randrange(32); t = '_b32' if self.w == 32 else '_b64'; self.EX, self.VC, sv = ('exec_lo', 'vcc_lo', 's24') if self.w == 32 else ('exec', 'vcc', 's[24:25]'); self.sv = sv; self.skip = r.random() < .5; n = len(self.a); q = next(NL)
        self.a += [f'v_bfe_u32 v2, v{p}, {b}, 1', f'v_cmp_ne_u32 {self.VC}, 0, v2', f's_and_saveexec{t} {sv}, {self.VC}'] + ([f's_cbranch_execz L{q}'] if self.skip else []); self.lab = f'L{q}:'; self.on = [l for l in self.L if self.v[p][l] >> b & 1]; self.log.append(('exec', 'enter', self.a[n:]))
    def leave(self): n = len(self.a); self.a += ([self.lab] if self.skip else []) + [f's_mov_b{self.w} {self.EX}, {self.sv}']; self.on = self.L; self.log.append(('exec', 'leave', self.a[n:]))
    def put(self, reg, vals):
        o = self.v.get(reg, [0] * self.w); on = set(self.on); self.v[reg] = [vals[l] if l in on else o[l] for l in self.L]
    def regs(self, n): b = self.r.choice([p for p in POOL if p + n - 1 <= POOL[-1]]); return b
    def rng(self, b, n): return f'v{b}' if n == 1 else f'v[{b}:{b + n - 1}]'
    def addr(self, size, space, load):
        """emit an address; returns (operand text builder, per-lane byte address)"""
        r = self.r; align = min(size, 4) if size != 8 else 8; align = {12: 4, 16: 16 if space == 'lds' else 4}.get(size, align); top = (64 - size) // align
        cross = load and r.random() < .3; lane = '1'; base = self.v[1]
        if cross:
            k = r.randrange(1, self.w); self.a += [f'v_add_nc_u32 v3, {k}, v0', f'v_and_b32 v3, {self.w - 1}, v3', 'v_lshlrev_b32 v3, 6, v3']; base = [((l + k) % self.w) * 64 for l in self.L]; lane = '3'
        imm = r.randrange(top + 1) * align if r.random() < .7 else 0
        if imm == 0 or r.random() < .3:
            p = r.choice(POOL); mask = 0
            for b in range(6):
                if (1 << b) >= align and (mask | 1 << b) + imm + size <= 64 and r.random() < .8: mask |= 1 << b
            self.a += [f'v_and_b32 v2, {mask}, v{p}', f'v_add_nc_u32 v2, v{lane}, v2']; base = [b + (x & mask) for b, x in zip(base, self.v[p])]; lane = '2'
        return lane, base, imm
    def step(self):
        r = self.r; kinds = self.only or ['lds', 'lds', 'lds', 'raw', 'raw', 'str', 'glb', 'glb', 'alu']; space = r.choice(kinds)
        if space == 'alu':
            d, a, b = r.choice(POOL), r.choice(POOL), r.choice(POOL); op, f = r.choice([('v_xor_b32', lambda x, y: x ^ y), ('v_add_nc_u32', lambda x, y: (x + y) & M), ('v_mul_lo_u32', lambda x, y: (x * y) & M)]); self.a.append(f'{op} v{d}, v{a}, v{b}'); self.put(d, [f(x, y) for x, y in zip(self.v[a], self.v[b])]); self.log.append(('alu', 'op', [self.a[-1]])); return
        what = r.choice(['load', 'load', 'store', 'store', 'atomic']); mem = self.lds if space == 'lds' else self.rw; start = len(self.a)
        if what == 'atomic':
            bits = r.choice([32, 32, 64]); size = bits // 8; n = size // 4; op = r.choice(ATOM + (['rsub', 'mskor'] if space == 'lds' else [])); rtn = r.random() < .6 or (space == 'lds' and op == 'swap'); lane, base, imm = self.addr(size, space, False); d = self.regs(n); c = self.regs(n)
            if op == 'cmpswap' and space != 'lds':
                d = self.regs(2 * n); c = d + n
            if r.random() < .5 and op == 'cmpswap':   # make the compare hit often: load the word first
                t = self.access('b64' if n == 2 else 'b32', space, lane, imm, f'v[12:13]' if n == 2 else 'v12', True); self.a.append(t); old = [int.from_bytes(mem[x + imm:x + imm + size], 'little') for x in base]
                tgt = d if space == 'lds' else c
                for q in range(n): self.a.append(f'v_mov_b32 v{tgt + q}, v{12 + q}'); self.put(tgt + q, [(y >> 32 * q) & M for y in old])
            W = lambda b: [sum(self.v[b + q][l] << 32 * q for q in range(n)) for l in self.L]; A, B = W(d), W(c); res = self.regs(n) if space == 'lds' else d; out = []
            for l in self.L:
                x = base[l] + imm; m = int.from_bytes(mem[x:x + size], 'little'); out.append(m)
                if l not in self.on: continue
                if space == 'lds' and op == 'cmpswap': y = atom(op, m, B[l], A[l], bits)
                else: y = atom(op, m, A[l], B[l], bits)
                mem[x:x + size] = y.to_bytes(size, 'little')
            off = f' offset:{imm}' if imm else ''
            if space == 'lds':
                nm = DSAT[op]; nm = f'ds_{"wrxchg_rtn_b" if op == "swap" else nm.rsplit("_", 1)[0] + ("_rtn_" if rtn else "_") + nm.rsplit("_", 1)[1]}{bits}'; two = op in ('cmpswap', 'mskor'); self.a.append(f'{nm} ' + (f'{self.rng(res, n)}, ' if rtn else '') + f'v{lane}, {self.rng(d, n)}' + (f', {self.rng(c, n)}' if two else '') + off)
            else:
                g = ' glc' if rtn else ''; x2 = '_x2' if n == 2 else ''; data = self.rng(d, 2 * n if op == 'cmpswap' else n)
                if space == 'glb': A_ = self.gaddr(lane); self.a.append(f'global_atomic_{op}{x2} ' + (f'{self.rng(d, n)}, ' if rtn else '') + f'{A_[0]}, {data}, {A_[1]}{off}{g}')
                else: self.a.append(f'buffer_atomic_{op}{x2} {data}, {self.baddr(space, lane)}{off}{g}')
            if rtn:
                for q in range(n): self.put(res + q, [(y >> 32 * q) & M for y in out])
        elif what == 'load':
            k = r.choice(list(LD)); size, n = LD[k]; lane, base, imm = self.addr(size, space, True); d = self.regs(n); half = None
            if k in D16N and r.random() < .5: half = r.choice(['lo', 'hi'])
            two = space == 'lds' and k in ('b32', 'b64') and r.random() < .3
            if two:
                d = self.regs(2 * n); i0, i1 = [r.randrange((64 - size) // size + 1) for _ in range(2)]; lane, base = '1', self.v[1]; self.a.append(f'ds_read2_{k} {self.rng(d, 2 * n)}, v1 offset0:{i0} offset1:{i1}')
                got = [mem[b + i0 * size:b + i0 * size + size] + mem[b + i1 * size:b + i1 * size + size] for b in base]; n *= 2
            else:
                self.a.append(self.access(k, space, lane, imm, self.rng(d, n), True, half)); got = [mem[b + imm:b + imm + size] for b in base]
            for l in self.on:
                if n == 1 and size < 4:
                    x = int.from_bytes(got[l], 'little', signed=k[0] == 'i')
                    if half is None: self.v.setdefault(d, [0] * self.w); self.v[d] = self.v[d][:l] + [x & M] + self.v[d][l + 1:]
                    else: o = self.v[d][l]; x &= 0xffff; self.v[d] = self.v[d][:l] + [(o & 0xffff0000 | x) if half == 'lo' else (o & 0xffff | x << 16)] + self.v[d][l + 1:]
            if size >= 4:
                for q in range(n): self.put(d + q, [int.from_bytes(g[4 * q:4 * q + 4], 'little') for g in got])
        else:
            k = r.choice(['u8', 'u16', 'b32', 'b64', 'b96', 'b128']); size, n = LD[k]; lane, base, imm = self.addr(size, space, False); d = self.regs(n); hi = k in ('u8', 'u16') and r.random() < .5
            two = space == 'lds' and k in ('b32', 'b64') and r.random() < .3
            if two:
                e = self.regs(n); i0 = r.randrange(64 // size); i1 = r.choice([i for i in range(64 // size) if i != i0]); self.a.append(f'ds_write2_{k} v1, {self.rng(d, n)}, {self.rng(e, n)} offset0:{i0} offset1:{i1}')
                for l in self.on:
                    for b, i in ((d, i0), (e, i1)): x = l * 64 + i * size; mem[x:x + size] = b''.join(self.v[b + q][l].to_bytes(4, 'little') for q in range(n))
            else:
                self.a.append(self.access(k, space, lane, imm, self.rng(d, n), False, 'hi' if hi else None))
                for l in self.on:
                    x = base[l] + imm; raw = b''.join(self.v[d + q][l].to_bytes(4, 'little') for q in range(n)); raw = raw[2:] if hi else raw; mem[x:x + size] = raw[:size]
        self.a += ['s_waitcnt 0', 's_waitcnt_vscnt null, 0']; self.log.append((space, what, self.a[start:]))
    def gaddr(self, lane):
        if self.r.random() < .5: return f'v{lane}', 's[20:21]'
        self.a += [f'v_add_co_u32 v12, vcc_lo, s20, v{lane}' if self.w == 32 else f'v_add_co_u32 v12, vcc, s20, v{lane}', 'v_mov_b32 v13, s21', 'v_add_co_ci_u32_e32 v13, vcc_lo, 0, v13, vcc_lo' if self.w == 32 else 'v_add_co_ci_u32_e32 v13, vcc, 0, v13, vcc']; return 'v[12:13]', 'off'
    def baddr(self, space, lane):
        if space == 'raw': return f'v{lane}, s[8:11], 0 offen'
        self.a += [f'v_lshrrev_b32 v14, 4, v{lane}', f'v_and_b32 v15, 15, v{lane}']; return 'v[14:15], s[12:15], 0 idxen offen'
    def access(self, k, space, lane, imm, regs, load, half=None):
        off = f' offset:{imm}' if imm else ''
        if space == 'lds':
            if load: nm = f'ds_read_{k}' + ({'lo': '_d16', 'hi': '_d16_hi'}[half] if half else '')
            else: nm = 'ds_write_' + k.replace('u', 'b') + ('_d16_hi' if half else '')
            return f'{nm} {regs}, v{lane}{off}' if load else f'{nm} v{lane}, {regs}{off}'
        if load: nm = BUFN[k] if half is None else D16N[k if k != 'i16' else 'u16'] + ('_hi' if half == 'hi' else '')
        else: nm = {'u8': 'byte', 'u16': 'short'}.get(k, BUFN[k]) + ('_d16_hi' if half else '')
        pre = 'load' if load else 'store'
        if space == 'glb':
            A, S_ = self.gaddr(lane); return f'global_{pre}_{nm} {regs}, {A}, {S_}{off}' if load else f'global_{pre}_{nm} {A}, {regs}, {S_}{off}'
        return f'buffer_{pre}_{nm} {regs}, {self.baddr(space, lane)}{off}'
def run(binary, inp, rw, P, icd, tag, keep=False):
    env = dict(os.environ, VK_ICD_FILENAMES=icd, LP_NATIVE_VECTOR_WIDTH='1024', MESA_SHADER_CACHE_DISABLE='true', ANYPS5_REQUIRE_VULKAN='1', ANYPS5_NO_SHADER_CACHE='1', XDG_RUNTIME_DIR='/tmp/claude-0/s/148478877255/scratchpad/flip/xdg')
    codes = assemble([(p.w, p.a) for p in P]); f = D + tag
    with open(f + '.in', 'wb') as h:
        h.write(struct.pack('<I', len(codes))); h.write(inp.astype('<u4').tobytes()); h.write(bytes(rw))
        for p, c in zip(P, codes): h.write(struct.pack('<II', p.w, len(c))); h.write(c.tobytes())
    q = subprocess.run([binary, f + '.in', f + '.out'], env=env, capture_output=True, timeout=900); d = open(f + '.out', 'rb').read() if os.path.exists(f + '.out') else b''; at = 0; out = []
    for p in P:
        if at + 8 > len(d): out.append(('stop', f'runner stopped rc={q.returncode} ' + q.stderr.decode(errors='replace')[-300:])); continue
        st, ln = struct.unpack_from('<II', d, at); at += 8; msg = d[at:at + ln].decode(errors='replace').strip(); at += ln
        O = np.frombuffer(d, '<u4', 4096, at).reshape(64, 64); at += 16384; R = d[at:at + RW]; at += RW
        if st: out.append(('refused', msg)); continue
        bad = []
        for i, v in enumerate(POOL):
            for l in range(p.w):
                if int(O[l, i]) != p.v[v][l]: bad.append(f'v{v} lane {l} got {int(O[l, i]):#x} want {p.v[v][l]:#x}'); break
        L = O[:p.w, 24:40].astype('<u4').tobytes()
        if L != bytes(p.lds[:64 * p.w]): x = next(i for i in range(len(L)) if L[i] != p.lds[i]); bad.append(f'lds byte {x:#x} got {L[x]:#x} want {p.lds[x]:#x}')
        if R != bytes(p.rw): x = next(i for i in range(RW) if R[i] != p.rw[i]); bad.append(f'buffer byte {x:#x} got {R[x]:#x} want {p.rw[x]:#x}')
        out.append(('ok', '') if not bad else ('wrong', '; '.join(bad[:3]) + f' ({len(bad)} places)'))
    return out
if __name__ == '__main__':
    binary, icd, wave, seed, count, n = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); only = sys.argv[7].split(',') if len(sys.argv) > 7 else None; r = random.Random(seed); inp = inputs(r); rw = bytes(r.getrandbits(8) for _ in range(RW)); t = time.time()
    P = [Mem(r, inp, rw, wave, n, only) for _ in range(count)]; R = run(binary, inp, rw, P, icd, f'mm{os.getpid()}'); c = collections.Counter(x[0] for x in R); print(f'wave{wave} seed {seed} {count} programs of {n}', dict(c), f'{time.time() - t:.0f}s')
    seen = collections.Counter()
    for i, x in enumerate(R):
        if x[0] != 'ok':
            k = (x[0], re.sub(r'0x[0-9a-f]+|\d+', '#', x[1])[:90]); seen[k] += 1
            if seen[k] <= 2: print('  ', i, x[0], x[1][:330])
