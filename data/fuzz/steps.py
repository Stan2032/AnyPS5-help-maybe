"""Steps the lane check takes: chain.py programs, printed per wave half.  steps.py BIN WAVE STYLE SKIP N...   (needs the counting library)"""
import sys, subprocess, re, random, os
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path.insert(0, S + '/fz'); argv = sys.argv[1:]; sys.argv = ['x']; import chain; from chain import *
import wf
binary, wave, style, skip = argv[0], int(argv[1]), argv[2], int(argv[3]); inp = inputs(random.Random(1)); real = subprocess.run; got = []
def keep(*a, **k):
    q = real(*a, **k); t = '\n'.join(z.decode(errors='replace') if isinstance(z, bytes) else z for z in (q.stderr, q.stdout) if z); got.extend(re.findall(r'lanesteps .*', t)); return q
wf.subprocess.run = keep; os.environ['APS5_LANE_STEPS'] = '1'
for n in map(int, argv[4:]):
    got.clear(); p = Chain(random.Random(7), inp, wave, {'style': style, 'skip': skip, 'n': n, 'sel': 'rfl', 'cmp': 'x32', 'upd': 'andn2rem', 'order': 'order'}); y = batch(binary, inp, [p], f'{S}/mesa/lvp32l.json', f'st{os.getpid()}')[0]; print(f'wave{wave} {style} skip={skip} joins={n}: {y[0]} |', ' | '.join(x[10:] for x in dict.fromkeys(got)), flush=True)
