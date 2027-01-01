"""T# chosen by a condition from user data (s_cselect_b32): one texture, known before the shader runs."""
import sys; sys.path.insert(0, '/tmp/claude-0/s/148478877255/scratchpad/lc')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import asm, plan
U = plan.HEAD + ['s_cmp_lg_u32 s16, 0'] + [f's_cselect_b32 s{8 + d}, s{32 + d}, s{8 + d}' for d in range(8)] + plan.TAIL
V = plan.HEAD + ['s_cmp_lg_u32 s16, 0', 's_cselect_b32 vcc_lo, -1, 0'] + [l for d in range(8) for l in (f'v_mov_b32 v{2 + d}, s{32 + d}', f'v_cndmask_b32 v{2 + d}, s{8 + d}, v{2 + d}, vcc_lo')] + [f'v_readfirstlane_b32 s{8 + d}, v{2 + d}' for d in range(8)] + plan.TAIL
for n, l in (('Uniform', U), ('UniformMask', V)): w = asm.assemble('\n'.join(l) + '\n', 32); print(n, len(w)); print(asm.cpp(n, w))
