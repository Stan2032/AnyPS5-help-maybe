"""Re-make program INDEX of a scramble run and run it alone.  scone.py BIN ICD WAVE SEED COUNT GEN INDEX [show]"""
import sys; argv = sys.argv[1:]; sys.argv = ['x']; import scramble; from scramble import *
binary, icd, wave, seed, count, gen, index = argv[0], argv[1], *map(int, argv[2:5]), argv[5], int(argv[6]); r = random.Random(seed); inp = inputs(r); P, sk = make(r, inp, wave, count, gen); p = P[index]
if 'show' in argv: print('\n'.join(p.a)); print({k: v for k, v in p.sh.items()})
print(batch(binary, inp, [p], icd, f'so{os.getpid()}')[0])
