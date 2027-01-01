"""One valid program: text, strict and normal plan, and the GPU result.  ptone.py TOOL SEED INDEX WAVE [LIB]"""
import sys; A = sys.argv[1:]; sys.argv = ['x'] + A; import plantruth; from plantruth import *
tool, seed, index, wave = A[0], int(A[1]), int(A[2]), int(A[3]); r = random.Random(seed); inp = inputs(r); P = []
while len(P) <= index:
    try: P.append(LW(r, inp, wave, {}))
    except (AssertionError, TypeError): pass
p = P[index]; print(p.sh); print('strict:', plan(tool, [p])[0][:100])
B = f'{S}/ts/build/tests/agc_driver_fuzz_tables_tests'
if len(A) > 4: os.environ['LD_LIBRARY_PATH'] = f'{S}/wl/{A[4]}'
print('gpu:', judge(B, inp, [p], f'{S}/mesa/lvp32l.json', f'po{os.getpid()}')[0]); print('\n'.join(p.text()))
