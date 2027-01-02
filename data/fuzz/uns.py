"""One program of ptcmp.py's stream: text, which lane had not loaded, and the GPU verdict.  uns.py SEED COUNT GEN WAVE INDEX LIB [ICD]"""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A; import plantruth; from plantruth import *
seed, count, g, wave, index, lib = int(A[0]), int(A[1]), A[2], int(A[3]), int(A[4]), A[5]; icd = A[6] if len(A) > 6 else 'lvp32l.json'; r = random.Random(seed); inp = inputs(r); more = [inputs(random.Random(seed * 1000 + i)) for i in range(4)]
P, _ = make(r, inp, wave, count, g); p = P[index]
for k, q in enumerate([inp] + more):
    try: z = watched(p.a, q, wave, 3000); print('input', k, 'bad reads', z.bad, 'of', z.reads)
    except Exception as e: print('input', k, type(e).__name__, e)
os.environ['LD_LIBRARY_PATH'] = f'{S}/wl/{lib}'; B = f'{S}/ts/build/tests/agc_driver_fuzz_tables_tests'
for k, q in enumerate([inp] + more):
    try: z = Mut(p.base, p.a, rdna.run(p.a, q, wave, 3000), [p.sh['what']])
    except Exception as e: print('gpu, input', k, type(e).__name__); continue
    print('gpu, input', k, judge(B, q, [z], f'{S}/mesa/{icd}', f'un{os.getpid()}')[0])
print('\n'.join(p.text()))
