"""The three GPU programs of DescriptorWebFaults: even lanes (in every subgroup of 2 or more lanes) take the second choice when the selector is 1."""
import sys; sys.path.insert(0, '/tmp/claude-0/s/148478877255/scratchpad/lc')
import io, contextlib, re
with contextlib.redirect_stdout(io.StringIO()):
    import asm, plan
H = ['s_load_dwordx8 s[8:15], s[0:1], null', 's_load_dwordx4 s[20:23], s[0:1], 0x20', 's_load_dwordx4 s[24:27], s[0:1], 0x40', 's_load_dword s16, s[0:1], 0x50']
O = ['s_load_dwordx8 s[32:39], s[0:1], 0x60']
C = ['s_waitcnt lgkmcnt(0)', 'v_and_b32 v10, 1, v0', 'v_cmp_gt_u32 vcc_lo, s16, v10']
T = ['image_sample_lz v[0:3], v[0:1], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D', 's_waitcnt vmcnt(0)', 'buffer_store_dword v0, off, s[24:27], 0', 's_endpgm']
img = [l for d in range(8) for l in (f'v_mov_b32 v{2 + d}, s{32 + d}', f'v_cndmask_b32 v{2 + d}, s{8 + d}, v{2 + d}, vcc_lo')]
smp = [l for d in range(4) for l in (f'v_mov_b32 v{2 + d}, {6 if d == 0 else 0}', f'v_cndmask_b32 v{2 + d}, s{20 + d}, v{2 + d}, vcc_lo')] + ['v_mov_b32 v0, 1.5', 'v_mov_b32 v1, 0']
P = {'LaneChoiceCode': H + O + C + img + [f'v_readfirstlane_b32 s{8 + d}, v{2 + d}' for d in range(8)] + T,
     'NumberedLaneChoiceCode': H + O + C + img + ['s_ff1_i32_b32 s17, exec_lo'] + [f'v_readlane_b32 s{8 + d}, v{2 + d}, s17' for d in range(8)] + T,
     'SamplerLaneChoiceCode': H + C + smp + [f'v_readfirstlane_b32 s{20 + d}, v{2 + d}' for d in range(4)] + T}
F = 'core/libs/prx/libSceAgcDriver/tests/execution/DescriptorWebFaults.cpp'
s = open(F).read()
for n, l in P.items():
    w = asm.assemble('\n'.join(l) + '\n', 32); new = asm.cpp(n, w)
    m = re.search(r'alignas\(256\) constexpr std::array<std::uint32_t, \d+> ' + n + r'\{\n.*?\};\n', s, re.S); assert m, n
    lines = [', '.join(f'0x{x:08x}u' for x in w[i:i + 12]) for i in range(0, len(w), 12)]
    s = s[:m.start()] + f'alignas(256) constexpr std::array<std::uint32_t, {len(w)}> {n}{{\n    ' + ',\n    '.join(lines) + '};\n' + s[m.end():]
open(F, 'w').write(s)
