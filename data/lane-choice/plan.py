"""Programs for the plan tests (ShaderMemory.cpp) and the single-read GPU tests (DescriptorWebFaults.cpp)."""
from asm import assemble, cpp
HEAD = ['s_load_dwordx8 s[8:15], s[0:1], 0x0', 's_load_dwordx8 s[32:39], s[0:1], 0x60', 's_load_dwordx4 s[20:23], s[0:1], 0x20', 's_load_dwordx4 s[24:27], s[0:1], 0x40', 's_load_dword s16, s[0:1], 0x50', 's_waitcnt 0']
TAIL = ['image_sample_lz v[0:3], v[0:1], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D', 's_waitcnt vmcnt(0)', 'buffer_store_dword v0, off, s[24:27], 0', 's_endpgm']
pick = lambda cond: [cond] + [l for d in range(8) for l in (f'v_mov_b32 v{2 + d}, s{32 + d}', f'v_cndmask_b32 v{2 + d}, s{8 + d}, v{2 + d}, vcc_lo')]
P = {}
# lanes below the selector's bit choose the second T#: selector 0 -> lane 0 keeps the first one, selector 1 -> lane 0 takes the second
COND = 'v_cmp_gt_u32 vcc_lo, s16, v0'
P['FirstLane'] = HEAD + pick(COND) + [f'v_readfirstlane_b32 s{8 + d}, v{2 + d}' for d in range(8)] + TAIL
P['ReadLane'] = HEAD + pick(COND) + ['s_ff1_i32_b32 s17, exec_lo'] + [f'v_readlane_b32 s{8 + d}, v{2 + d}, s17' for d in range(8)] + TAIL
P['TwoLanes'] = HEAD + pick(COND) + [f'v_readfirstlane_b32 s{8 + d}, v{2 + d}' for d in range(4)] + ['v_cmpx_lt_u32 3, v0'] + [f'v_readfirstlane_b32 s{8 + d}, v{2 + d}' for d in range(4, 8)] + TAIL
P['TwoIndices'] = HEAD + pick(COND) + [f'v_readlane_b32 s{8 + d}, v{2 + d}, {0 if d < 4 else 5}' for d in range(8)] + TAIL
# the lane number is loaded, overwritten and loaded again: the two halves come from different lanes although both loads have the same operands
LOAD = lambda s: ['global_load_dword v21, v20, s[24:25] offset:4 glc', 's_waitcnt 0', f'v_readfirstlane_b32 s{s}, v21']
P['ReloadedLane'] = HEAD + pick(COND) + ['v_mov_b32 v20, 0'] + LOAD(17) + [f'v_readlane_b32 s{8 + d}, v{2 + d}, s17' for d in range(4)] + ['buffer_store_dword v20, off, s[24:27], 4 glc', 's_waitcnt_vscnt null, 0'] + LOAD(28) + [f'v_readlane_b32 s{8 + d}, v{2 + d}, s28' for d in range(4, 8)] + TAIL
if __name__ == '__main__':
    for k, v in P.items():
        w = assemble('\n'.join(v) + '\n', 32); print(k, len(w)); print(cpp(k, w))
