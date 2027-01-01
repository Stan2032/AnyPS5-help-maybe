import sys, os, random, time, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import *; from wide import Wide
S = '/tmp/claude-0/s/148478877255/scratchpad'
def env(icd, caps='avx', width='256'):
    width = '1024' if '32l' in icd else width
    e = dict(os.environ); e.update(GALLIUM_OVERRIDE_CPU_CAPS=caps, LP_NATIVE_VECTOR_WIDTH=width, MESA_SHADER_CACHE_DISABLE='true', ANYPS5_REQUIRE_VULKAN='1', ANYPS5_NO_SHADER_CACHE='1', XDG_RUNTIME_DIR=S + '/flip/xdg', VK_ICD_FILENAMES=icd); return e
def compare(p, outs, got):
    bad = []
    for i, d in enumerate(outs):
        w = np.flatnonzero(got[:p.wave, i] != (p.v[d] & M))
        if len(w): bad.append((i, d, int(w[0]), int(got[w[0], i]), int(p.v[d][w[0]]), len(w)))
    return bad
def main():
    binary, seed, count, tag, icd = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
    ops = int(sys.argv[6]) if len(sys.argv) > 6 else 40
    rng = random.Random(seed); inp = inputs(rng); t = time.time(); progs = []
    for i in range(count):
        p = Wide(rng, inp, int(os.environ.get('WAVE', 0)) or rng.choice([32, 64]), ops); outs = p.ops[-64:] if rng.random() < .5 else p.ops[-3:]; progs.append((p, outs))
    res, pr = run(binary, inp, [(p.wave, p.text(outs=o)) for p, o in progs], tag, env(icd))
    if len(res) != count: print('RUNNER STOPPED after', len(res), pr.returncode, pr.stderr.decode(errors='replace')[-600:])
    err = {}; wrong = []
    for n, ((p, o), (st, msg, got)) in enumerate(zip(progs, res)):
        if st: err.setdefault(re.sub(r'0x[0-9a-f]+|\d+', '#', msg)[:160], []).append(n); continue
        b = compare(p, o, got)
        if b: wrong.append((n, b))
    print(f'{tag}: seed={seed} programs={len(res)} refused={sum(map(len, err.values()))} wrong={len(wrong)} in {time.time() - t:.0f}s')
    for k, v in sorted(err.items(), key=lambda x: -len(x[1]))[:8]: print('  refused', len(v), k, 'first', v[0])
    for n, b in wrong[:6]:
        p, o = progs[n]; i, d, lane, g, w, c = b[0]; line = [x for x in p.asm if re.search(rf'\bv{d}\b,', x.split(' ', 1)[1].split(',')[0] + ',')]
        print(f'  wrong program {n} wave{p.wave}: v{d} lane {lane} got {g:#010x} want {w:#010x} ({c} lanes, {len(b)} outputs) | {line[:1]}')
if __name__ == '__main__': main()
