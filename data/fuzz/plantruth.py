"""Plan verdict against the truth, no GPU.  plantruth.py TOOL SEED COUNT GEN(lw|wf|valid) WAVE INPUTS
Truth: at an image read there must be ONE load instruction whose latest execution gave every active lane the T# VGPRs it reads
(a load that ran with no lanes on changes nothing, so the load before it can still be that one).
A program planned as tables with a lane that was not is UNSOUND.  A refused program without such a lane on any input is only 'not proven'."""
import sys; argv = sys.argv[1:]; sys.argv = ['x']; import scramble; from scramble import *; import gen, tempfile, time
class Watch(rdna.CPU):
    def __init__(self, inp, wave): super().__init__(inp, wave); self.who = {}; self.runs = {}; self.at = -1; self.src = {}; self.bad = 0; self.reads = 0
    def wv(self, n, x):
        w = self.who.setdefault(n, {}); k = (self.at, self.runs.get(self.at, 0))
        for l in range(self.w): w.update({l: k}) if self.exec >> l & 1 else None
        super().wv(n, x)
    def one(self, n):
        w = self.who.get(n, {}); k = {w.get(l) for l in range(self.w) if self.exec >> l & 1}
        return len(k) == 1 and None not in k and self.runs[next(iter(k))[0]] == next(iter(k))[1]
def watched(lines, inp, wave, cap):
    c = Watch(inp, wave); P, L = [], {}
    for l in lines:
        for q in l.split('\n'):
            q = q.strip()
            if not q: continue
            if q.endswith(':'): L[q[:-1]] = len(P)
            else: P.append(split_(q))
    pc = n = 0
    while pc < len(P):
        n += 1
        if n > cap: raise rdna.Endless()
        op, a = P[pc]; pc += 1
        if op.startswith('s_cbranch'):
            k = op[10:]
            if {'execz': c.exec == 0, 'execnz': c.exec != 0, 'scc1': c.scc == 1, 'scc0': c.scc == 0}[k]: pc = L[a[0]]
            continue
        if op == 'image_load' and c.exec:
            b = int(re.search(r's\[(\d+):', a[2])[1]); v = [c.src.get(b + j) for j in range(8)]
            if None not in v:
                c.reads += 1
                if not all(c.one(x) for x in v): c.bad += 1
        c.at = pc; c.runs[pc] = c.runs.get(pc, 0) + 1; rdna.step(c, op, a)
        if op in ('v_readfirstlane_b32', 'v_readlane_b32'): c.src[int(a[0][1:])] = int(a[1][1:])
        elif op.startswith('s_buffer_load'): b = int(rdna.REG.match(a[0])[4]); [c.src.pop(b + j, None) for j in range(8)]
    return c
split_ = rdna.split
def plan(tool, P):
    X = [(p.w, [re.sub(r'\bL(\d+)\b', rf'P{j}_\1', l) for l in p.text()]) for j, p in enumerate(P)]; C = gen.assemble(X); f = f'{S}/fz/pt{os.getpid()}'
    with open(f + '.in', 'w') as h: [h.write(f'{j}:cs {p.w} ' + ' '.join(f'{int(x):x}' for x in c) + '\n') for j, (p, c) in enumerate(zip(P, C))]
    e = dict(os.environ, GALLIUM_OVERRIDE_CPU_CAPS='avx', LP_NATIVE_VECTOR_WIDTH='256', ANYPS5_NO_SHADER_CACHE='1', XDG_RUNTIME_DIR=S + '/flip/xdg', VK_ICD_FILENAMES=S + '/mesa/lvp26.2.6.json', APS5_STRICT_DESCRIPTOR_WEBS='1')
    o = subprocess.run([tool, '--plan-programs', f + '.in'], env=e, capture_output=True, text=True); R = [None] * len(P)
    for l in o.stdout.splitlines(): n, r = l.split(' ', 1); R[int(n.split(':')[0])] = r
    os.remove(f + '.in'); assert None not in R, o.stderr[-500:]; return R
if __name__ == '__main__':
    tool, seed, count, g, wave, K = argv[0], int(argv[1]), int(argv[2]), argv[3], int(argv[4]), int(argv[5]); r = random.Random(seed); inp = inputs(r); more = [inputs(random.Random(seed * 1000 + i)) for i in range(K)]; t0 = time.time()
    if g == 'valid':
        P = []
        while len(P) < count:
            try: P.append(LW(r, inp, wave, {}))
            except (AssertionError, TypeError): pass
    else: P, _ = make(r, inp, wave, count, g)
    R = plan(tool, P); c = collections.Counter(); out = []
    for i, (p, v) in enumerate(zip(P, R)):
        m = re.match(r'images (\d+) tables (\d+)', v); kind = 'refused' if not m else 'no image' if m[1] == '0' else 'table' if m[1] == m[2] else 'mixed'; bad = reads = ran = 0
        for q in [inp] + more:
            try: z = watched(p.a, q, wave, 3000); bad += z.bad; reads += z.reads; ran += 1
            except (rdna.Undefined, rdna.Endless, NotImplementedError, KeyError): pass
        truth = 'not run' if not ran else 'no read seen' if not reads else 'skipped lane' if bad else 'all loaded'; c[(kind, truth)] += 1
        if kind == 'table' and bad: out.append(i); print('UNSOUND', i, p.sh.get('what', '')[:300], flush=True)
    json.dump([[R[i][:60], P[i].a] for i in out], open(f'{S}/wl/pt.{g}.{wave}.{seed}.json', 'w'))
    print(f'{os.path.basename(tool)} {g} wave{wave} seed {seed}: {count} programs, {1 + K} inputs, {time.time() - t0:.0f} s', {' / '.join(k): v for k, v in sorted(c.items())})
