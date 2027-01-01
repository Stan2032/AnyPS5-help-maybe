import sys,json; from wf import *
binary, seed, count, icd, wave, idx = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), [int(x) for x in sys.argv[6].split(',')]; force = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}
r = random.Random(seed); inp = inputs(r); P = []
while len(P) < count:
    try: P.append(W(r, inp, wave, force))
    except AssertionError: pass
for i in idx:
    p = P[i]; res, pr = run(binary, inp, [(p.w, p.text())], 'wlog', env(icd)); print('####', i, p.sh, 'status', res[0][0] if res else pr.returncode, res[0][1][:1500] if res else ''); e = [l for l in pr.stderr.decode(errors='replace').split('\n') if l.strip()]; print('\n'.join(l[:420] for l in e[-6:]))
    if '-p' in sys.argv: print('\n'.join(p.a))
