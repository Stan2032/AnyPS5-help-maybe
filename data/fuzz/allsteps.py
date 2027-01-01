"""Distribution of lane-check steps over generated shaders.  allsteps.py BIN WAVE SEED PER STYLE  (counting library on LD_LIBRARY_PATH)"""
import sys, subprocess, re, os, random
argv = sys.argv[1:]; sys.argv = ['x']; import llvmw; from llvmw import *; import wf
binary, wave, seed, count, style = argv[0], int(argv[1]), int(argv[2]), int(argv[3]), argv[4]; real = subprocess.run; got = []
def keep(*a, **k):
    q = real(*a, **k); got.extend(re.findall(r'lanesteps half=(\d) implied=(\d) steps=(\d+) nodes=(\d+) atoms=(\d+) depth=(\d+) gaveup=(\d) blocks=(\d+) us=(\d+)', (q.stderr or b'').decode(errors='replace'))); return q
wf.subprocess.run = keep; os.environ['APS5_LANE_STEPS'] = '1'; r = random.Random(seed); inp = inputs(r); P = []
while len(P) < count:
    try: P.append(LW(r, inp, wave, {'style': style}))
    except (AssertionError, TypeError): pass
R = batch(binary, inp, P, f'{S}/mesa/lvp32l.json', f'as{os.getpid()}'); v = [tuple(map(int, g)) for g in got]
print(f'wave{wave} {style} seed {seed}: programs {len(P)}', dict(collections.Counter(x[0] for x in R)), 'checks', len(v), 'max steps', max(x[2] for x in v), 'nodes', max(x[3] for x in v), 'atoms', max(x[4] for x in v), 'depth', max(x[5] for x in v), 'blocks', max(x[7] for x in v), 'us max', max(x[8] for x in v), 'gave up', sum(x[6] for x in v))
