"""Hand-written programs against the interpreter.  v50 is the result.  from hand import check; check({name: [lines]})"""
import sys; sys.argv = ['x']; import scramble; from scramble import *
S = '/tmp/claude-0/s/148478877255/scratchpad'
def check(progs, binary=f'{S}/ts/build/tests/agc_driver_fuzz_tables_tests', icd=f'{S}/mesa/lvp32l.json', wave=32, seed=1):
    r = random.Random(seed); inp = inputs(r)
    for name, lines in progs.items():
        try: c = rdna.run(lines, inp, wave, 3000)
        except Exception as e: print(f'{name:34} interpreter: {type(e).__name__} {e}'); continue
        class P: pass
        p = P(); p.acc = 50; p.sh = {}; p.w = wave; p.v = {50: None}; p.a = []
        q = Mut(p, lines, c, []); x = batch(binary, inp, [q], icd, f'h{os.getpid()}')[0]; print(f'{name:34} {x[0]:8} {x[1][:110]}  (expected lane0 {int(q.v[50][0]):#x})', flush=True)
