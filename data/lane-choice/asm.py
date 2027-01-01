"""Test programs for the per-lane texture choice, as C++ arrays."""
import re, subprocess, sys
def words(text, wave):
    attr = '+wavefrontsize32,-wavefrontsize64' if wave == 32 else '-wavefrontsize32,+wavefrontsize64'
    p = subprocess.run(['llvm-mc-18', '-arch=amdgcn', '-mcpu=gfx1013', f'-mattr={attr}', '-show-encoding'], input=text, capture_output=True, text=True)
    assert p.returncode == 0 and 'error' not in p.stderr, p.stderr
    return p
def assemble(text, wave, tmp='/tmp/claude-0/s/148478877255/scratchpad/lc/a'):
    attr = '+wavefrontsize32,-wavefrontsize64' if wave == 32 else '-wavefrontsize32,+wavefrontsize64'
    open(tmp + '.s', 'w').write(text); subprocess.run(['llvm-mc-18', '-arch=amdgcn', '-mcpu=gfx1013', f'-mattr={attr}', '-filetype=obj', '-o', tmp + '.o', tmp + '.s'], check=True)
    subprocess.run(['llvm-objcopy-18', '-O', 'binary', '--only-section=.text', tmp + '.o', tmp + '.bin'], check=True); b = open(tmp + '.bin', 'rb').read(); return [int.from_bytes(b[i:i + 4], 'little') for i in range(0, len(b), 4)]
def loop(wave, read, body, image=True, sampler=False):
    w = wave == 32; t = 'b32' if w else 'b64'; E = 'exec_lo' if w else 'exec'; R = lambda a: f's{a}' if w else f's[{a}:{a + 1}]'
    regs = ([(8 + i, 2 + i) for i in range(8)] if image else []) + ([(16 + i, 16 + i) for i in range(4)] if sampler else [])
    o = [f's_mov_{t} {R(40)}, {E}', f's_mov_{t} {R(42)}, {E}', 'loop:']
    if read == 'lane': o.append(f's_ff1_i32_{t} s44, {R(40)}')
    for s, v in regs: o.append(f'v_readlane_b32 s{s}, v{v}, s44' if read == 'lane' else f'v_readfirstlane_b32 s{s}, v{v}')
    o.append(f's_mov_{t} {R(46)}, {E}')
    for s, v in regs: o.append(f'v_cmpx_eq_u32 s{s}, v{v}')
    o += body + [f's_andn2_{t} {R(40)}, {R(40)}, {E}', f's_andn2_{t} {E}, {R(46)}, {E}', 's_cbranch_execnz loop', f's_mov_{t} {E}, {R(42)}']
    return o
def program(wave, choice, read='first', tail=None):
    w = wave == 32; t = 'b32' if w else 'b64'; E = 'exec_lo' if w else 'exec'; V = 'vcc_lo' if w else 'vcc'; R = lambda a: f's{a}' if w else f's[{a}:{a + 1}]'
    o = ['v_lshrrev_b32 v14, 2, v0', 'v_mov_b32 v15, 0', 'v_mov_b32 v10, 0', 's_buffer_load_dwordx8 s[24:31], s[0:3], 0x0', 's_buffer_load_dwordx8 s[32:39], s[0:3], 0x20', 's_waitcnt lmcnt(0)' if False else 's_waitcnt 0', 'v_and_b32 v1, 1, v0', f'v_cmp_ne_u32 {V}, 0, v1']
    if choice == 'select':
        for i in range(8): o += [f'v_mov_b32 v{2 + i}, s{32 + i}', f'v_cndmask_b32 v{2 + i}, s{24 + i}, v{2 + i}, {V}']
    elif choice == 'exec':
        o += [f's_and_saveexec_{t} {R(50)}, {V}'] + [f'v_mov_b32 v{2 + i}, s{32 + i}' for i in range(8)] + [f's_xor_{t} {E}, {E}, {R(50)}'] + [f'v_mov_b32 v{2 + i}, s{24 + i}' for i in range(8)] + [f's_mov_{t} {E}, {R(50)}']
    o += loop(wave, read, ['image_load v[10:13], v[14:15], s[8:15] dmask:0xf dim:SQ_RSRC_IMG_2D'])
    return '\n'.join(o + ['s_waitcnt 0', 'buffer_store_dword v10, v0, s[4:7], 0 idxen', 's_endpgm']) + '\n'
def cpp(name, ws):
    rows = [', '.join(f'0x{x:08x}u' for x in ws[i:i + 8]) for i in range(0, len(ws), 8)]; return f'alignas(256) constexpr std::array<std::uint32_t, {len(ws)}> {name}{{\n    ' + ',\n    '.join(rows) + ',\n};\n'
if __name__ == '__main__':
    for name, a in (('ChosenFirstLaneWave32', (32, 'select', 'first')), ('ChosenReadLaneWave32', (32, 'select', 'lane')), ('ChosenUnderExecWave32', (32, 'exec', 'first')), ('ChosenFirstLaneWave64', (64, 'select', 'first'))): print(cpp(name, assemble(program(*a), a[0])))
