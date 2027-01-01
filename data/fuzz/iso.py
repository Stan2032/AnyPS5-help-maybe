import sys, random, re
from fuzz import *
binary, seed, count, ops, idx, icd = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
rng = random.Random(seed); inp = inputs(rng)
for i in range(count):
    p = Prog(rng, inp, rng.choice([32, 64]), ops, ['bits'] if os.environ.get('MODE') == 'bits' else None); o = p.ops[-64:] if rng.random() < .5 else p.ops[-3:]
    if i == idx: break
res, _ = run(binary, inp, [(p.wave, p.text(outs=o))], 'iso', env(icd)); bad = compare(p, o, res[0][2]); print('original', [(f'v{b[1]}', hex(b[3]), hex(b[4]), b[5]) for b in bad])
i0, d, lane = bad[0][:3]; want = p.v[d] & M
def text(asm): q = p.asm; p.asm = asm; t = p.text(outs=[d]); p.asm = q; return t
# keep only what the failing output depends on
need = {f'v{d}'}; keep = []
for l in reversed(p.asm):
    n, a = l.split(' ', 1); t = [x for x in re.findall(r'\b(?:[vs]\d+|vcc_lo|vcc)\b', a)]
    w = t[:1]
    if n.startswith('v_add_co') or n.startswith('v_sub_co'): w = t[:2]
    if n.startswith('s_cmp') or n.startswith('s_bitcmp'): w = []
    scc = n.startswith('s_')
    if any(x in need for x in w) or (scc and 'scc' in need):
        keep.append(l); need -= set(w); need |= set(t[len(w):])
        if n in ('s_addc_u32', 's_subb_u32', 's_cselect_b32'): need.add('scc')
        elif scc and not n.startswith(('s_mov', 's_mul', 's_bfm', 's_pack', 's_brev', 's_ff', 's_flbit', 's_sext')): need.discard('scc')
keep.reverse(); r, _ = run(binary, inp, [(p.wave, text(keep))], 'iso', env(icd)); g = r[0][2][:p.wave, 0]; w = np.flatnonzero(g != want)
print(f'slice of {len(keep)} instructions, wave{p.wave}, wrong lanes {len(w)}', r[0][0], r[0][1][:200]); print('\n'.join(keep))
regs = sorted({x for l in keep for x in re.findall(r'\bv\d+\b', l)}, key=lambda x: int(x[1:])); L = int(w[0]) if len(w) else lane
print('lane', L, {x: hex(int(p.v[int(x[1:])][L])) for x in regs if int(x[1:]) in p.v}, {f's{k}': hex(v) for k, v in p.sg.items() if f's{k}' in ' '.join(keep)}, 'got', hex(int(g[L])), 'want', hex(int(want[L])))
