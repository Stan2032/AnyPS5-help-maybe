"""The new waterfall test programs, as C++ arrays.  tests.py [show NAME]"""
import sys; sys.path.insert(0, '/tmp/claude-0/s/148478877255/scratchpad/lc'); from asm import assemble, cpp
def regs(wave):
    w = wave == 32; return ('b32' if w else 'b64'), ('exec_lo' if w else 'exec'), ('vcc_lo' if w else 'vcc'), (lambda a: f's{a}' if w else f's[{a}:{a + 1}]')
def prologue(wave, older=True):
    t, E, V, R = regs(wave)
    return ['v_and_b32 v1, 3, v0', 'v_mov_b32 v14, 0', 'v_mov_b32 v15, 0', 'v_mov_b32 v10, 0'] + ([f'v_mov_b32 v{2 + i}, s{8 + i}' for i in range(8)] if older else load('v1')) + ['v_and_b32 v16, 7, v0', f's_mov_{t} {R(20)}, {E}', 'v_cmpx_ne_u32 7, v16']
def load(key): return [f'buffer_load_dwordx4 v[2:5], {key}, s[0:3], 0 idxen', f'buffer_load_dwordx4 v[6:9], {key}, s[0:3], 0 idxen offset:16', 's_waitcnt 0']
def waterfall(wave):
    t, E, V, R = regs(wave); o = ['lanes:'] + [f'v_readfirstlane_b32 s{32 + i}, v{2 + i}' for i in range(8)]
    for i in range(0, 8, 2): o += [f'v_cmp_eq_u64_e64 {V}, s[{32 + i}:{33 + i}], v[{2 + i}:{3 + i}]', f's_mov_{t} {R(28)}, {V}' if i == 0 else f's_and_{t} {R(28)}, {V}, {R(28)}']
    return o + [f's_and_saveexec_{t} {R(28)}, {R(28)}', 'image_load v[10:13], v[14:15], s[32:39] dmask:0xf dim:SQ_RSRC_IMG_2D', f's_xor_{t} {E}, {E}, {R(28)}', 's_cbranch_execnz lanes']
def epilogue(wave): t, E, V, R = regs(wave); return [f's_mov_{t} {E}, {R(20)}', 's_waitcnt 0', 'buffer_store_dword v10, v0, s[4:7], 0 idxen', 's_endpgm']
def branches(wave, stale=False):
    t, E, V, R = regs(wave)
    return prologue(wave) + load('v1') + [f'v_cmp_gt_u32 {V}, 4, v16', f's_and_saveexec_{t} {R(22)}, {V}', f's_xor_{t} {R(22)}, {E}, {R(22)}', 'v_lshrrev_b32 v14, 2, v0', f's_or_saveexec_{t} {R(24)}, {R(22)}', f's_xor_{t} {E}, {E}, {R(24)}', 'v_bfe_u32 v14, v0, 2, 6', f's_or_{t} {E}, {E}, {R(20 if stale else 24)}'] + waterfall(wave) + epilogue(wave)
def layers(wave, stale=False):
    t, E, V, R = regs(wave)
    o = prologue(wave, not stale) + ['v_lshrrev_b32 v14, 2, v0', 'v_bfe_u32 v17, v0, 1, 2', f's_mov_{t} {R(22)}, 0', 'layer:', 'v_add_nc_u32 v18, v1, v17', 'v_and_b32 v18, 3, v18', f's_mov_{t} {R(24)}, {E}']
    if stale: o += ['v_cmpx_ne_u32 2, v17']
    o += load('v18')
    if stale: o += [f's_mov_{t} {E}, {R(24)}']
    return o + waterfall(wave) + [f's_mov_{t} {E}, {R(24)}', f'v_cmp_eq_u32 {V}, 0, v17', 'v_add_nc_u32 v17, -1, v17', f's_or_{t} {R(22)}, {V}, {R(22)}', f's_andn2_{t} {E}, {E}, {R(22)}', 's_cbranch_execnz layer', f's_or_{t} {E}, {E}, {R(22)}'] + epilogue(wave)
T = {'BranchesWave32': (branches, 32, False), 'LayersWave32': (layers, 32, False), 'BranchesWave64': (branches, 64, False), 'LayersWave64': (layers, 64, False), 'BranchesStaleWave32': (branches, 32, True), 'LayersStaleWave32': (layers, 32, True)}
def code(name): f, w, s = T[name]; return assemble('\n'.join(f(w, s)) + '\n', w, '/tmp/claude-0/s/148478877255/scratchpad/wl/t/a')
if __name__ == '__main__':
    if len(sys.argv) > 2: f, w, s = T[sys.argv[2]]; print('\n'.join(f(w, s)))
    else:
        for n in T: print(cpp(n, code(n)))
