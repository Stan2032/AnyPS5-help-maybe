"""S# chosen per lane: lanes below the selector take a clamp-to-border S# made of constants, the others the zero S# of the SRT (wrap)."""
from asm import assemble, cpp
from plan import HEAD, COND
H = [l for l in HEAD if 's[32:39]' not in l]
body = [COND] + [l for d in range(4) for l in (f'v_mov_b32 v{2 + d}, {6 if d == 0 else 0}', f'v_cndmask_b32 v{2 + d}, s{20 + d}, v{2 + d}, vcc_lo')] + ['v_mov_b32 v0, 1.5', 'v_mov_b32 v1, 0.5']
T = ['image_sample_lz v[0:3], v[0:1], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D', 's_waitcnt vmcnt(0)', 'buffer_store_dword v0, off, s[24:27], 0', 's_endpgm']
w = assemble('\n'.join(H + body + [f'v_readfirstlane_b32 s{20 + d}, v{2 + d}' for d in range(4)] + T) + '\n', 32)
if __name__ == '__main__': print('Sampler', len(w)); print(cpp('Sampler', w))
