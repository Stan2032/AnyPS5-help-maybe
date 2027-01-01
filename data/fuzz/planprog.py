"""Random programs as words, in four dresses: compute, pixel, pixel after s_wqm, pixel after s_wqm with image_sample.  planprog.py OUT COUNT SEED"""
import sys; argv = sys.argv[1:]; sys.argv = ['x']; import scramble; from scramble import *; import gen
def dress(lines, wave, kind):
    l = [q.strip() for x in lines for q in x.split('\n') if q.strip()]
    if kind in ('wqm', 'smp'): l = ['s_wqm_b32 exec_lo, exec_lo' if wave == 32 else 's_wqm_b64 exec, exec'] + l
    if kind == 'smp': l = [re.sub(r'^image_load (v\d+), (v\[[^]]*\]), (s\[[^]]*\]) dmask:0x1 dim:SQ_RSRC_IMG_2D unorm$', r'image_sample \1, \2, \3, s[16:19] dmask:0x1 dim:SQ_RSRC_IMG_2D', x) for x in l]
    return l
if __name__ == '__main__':
    out, count, seed = argv[0], int(argv[1]), int(argv[2]); r = random.Random(seed); inp = inputs(r); Q = []
    for wave in (32, 64):
        n = 0
        while n < count:
            try: p = LW(r, inp, wave, {}); Q.append((wave, 'valid', p.text())); n += 1
            except (AssertionError, TypeError): pass
        for g in ('lw', 'wf'): P, _ = make(r, inp, wave, count, g); Q += [(wave, 'scr' + g, p.text()) for p in P]
    D = [(w, f'{i}:{k}:{d}', dress(t, w, d)) for i, (w, k, t) in enumerate(Q) for d in ('cs', 'ps', 'wqm', 'smp')]
    X = [(w, [re.sub(r'\bL(\d+)\b', rf'P{j}_\1', l) for l in t]) for j, (w, _, t) in enumerate(D)]; C = gen.assemble(X)
    with open(out, 'w') as h: [h.write(f'{n} {w} ' + ' '.join(f'{int(x):x}' for x in c) + '\n') for (w, n, _), c in zip(D, C)]
    print(len(Q), 'programs', len(D), 'lines')
