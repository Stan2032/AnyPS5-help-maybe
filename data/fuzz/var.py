import sys, copy; from wf import *
binary, icd, wave = sys.argv[1], sys.argv[2], int(sys.argv[3]); r = random.Random(77); inp = inputs(r); f = {"kind":"image","drop":0,"wrap":"none","count":1,"inner":"plain","src":"vload","sel":"rfl","cmp":"v32","upd":"andn2ex","order":"order"}
base = None
while base is None:
    p = W(r, inp, wave, f)
    if any('v_mul_u32_u24' in l for l in p.a): base = p
j = [i for i, l in enumerate(base.a) if 'image_load' in l][0]; d = int(re.search(r'image_load v(\d+)', base.a[j]).group(1)); acc = base.acc
V = {'as generated': base.a[j + 1:j + 3], 'mul into another register': [f'v_mul_u32_u24 v240, 5, v{d}', f'v_add_nc_u32 v{acc}, v{acc}, v240'], 'add 5 in place': [f'v_add_nc_u32 v{d}, 5, v{d}', f'v_add_nc_u32 v{acc}, v{acc}, v{d}'], 'xor in place': [f'v_xor_b32 v{d}, 5, v{d}', f'v_add_nc_u32 v{acc}, v{acc}, v{d}'], 'shift in place': [f'v_lshlrev_b32 v{d}, 2, v{d}', f'v_add_nc_u32 v{acc}, v{acc}, v{d}'], 'mov to another': [f'v_mov_b32 v240, v{d}', f'v_add_nc_u32 v{acc}, v{acc}, v240'],
 'mov of a constant to a fresh register': ['v_mov_b32 v240, 5', f'v_add_nc_u32 v{acc}, v{acc}, v{d}'], 'fresh register set before the loop': None, 'two accumulators': [f'v_add_nc_u32 v{acc}, v{acc}, v{d}', f'v_add_nc_u32 v{acc}, 1, v{acc}'], 'only the add': [f'v_add_nc_u32 v{acc}, v{acc}, v{d}']}
P = []
for k, l in V.items():
    q = copy.copy(base); q.a = base.a[:j + 1] + (l if l else V['mul into another register']) + base.a[j + 3:]
    if k.startswith('fresh register set'): q.a = ['v_mov_b32 v240, 0'] + q.a
    P.append(q)
R = batch(binary, inp, P, icd, f'var{os.getpid()}')
for k, x in zip(V, R): print(f'{k:42s}', 'refused' if x[0] == 'refused' else 'compiles', '' if x[0] != 'refused' else x[1][:0])
if '-p' in sys.argv: print('\n'.join(base.a)); print([x[1] for x in R if x[0] == 'refused'][0][:3000])
