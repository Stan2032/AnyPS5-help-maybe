"""One condition (or lane index) is loaded from the output buffer, overwritten, loaded again. T# picked with the first value, S# with the second.
usage: reload.py LIBDIR [ICD]; right = each picked with its own value"""
import sys,os,struct,subprocess
import webfuzz as w
from gen import assemble
from ptrfuzz import texel
ld=lambda r,p,o=0,n=8:'s_load_dwordx%d s[%d:%d], s[%d:%d], 0x%x'%(n,r,r+n-1,40+2*p,41+2*p,o)
BASE=w.HEAD+['s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0',ld(8,0),ld(56,1),ld(20,5,0,4),ld(64,6,0,4),'s_waitcnt 0']
def load(v): return ['buffer_load_dword v%d, off, s[24:27], 12 glc'%v,'s_waitcnt 0']
def store(x): return ['v_mov_b32_e32 v30, %s'%x,'buffer_store_dword v30, off, s[24:27], 12 glc','s_waitcnt 0','s_waitcnt_vscnt null, 0']
def pick(dst,a,b,n,cc,t): return [l for d in range(n) for l in ('v_mov_b32_e32 v%d, s%d'%(t+d,b+d),'v_cndmask_b32_e64 v%d, s%d, v%d, %s'%(t+d,a+d,t+d,cc))]
def first(dst,n,t): return ['v_readfirstlane_b32 s%d, v%d'%(dst+d,t+d) for d in range(n)]
def sel(dst,a,b,n): return ['s_cselect_b32 s%d, s%d, s%d'%(dst+d,b+d,a+d) for d in range(n)]
T=['image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_waitcnt 0','s_endpgm']
dead='0xdeadbeef'
B={}
B['lane mask, same value']=BASE+load(20)+['v_cmp_eq_u32_e64 s80, %s, v20'%'-1' if 0 else 'v_cmp_gt_i32_e64 s80, 0, v20']+pick(8,8,56,8,'s80',40)+pick(20,20,64,4,'s80',50)+first(8,8,40)+first(20,4,50)+T,(1,6)
B['lane mask, overwritten between']=BASE+load(20)+['v_cmp_gt_i32_e64 s80, 0, v20']+store('0')+load(21)+['v_cmp_gt_i32_e64 s81, 0, v21']+pick(8,8,56,8,'s80',40)+pick(20,20,64,4,'s81',50)+first(8,8,40)+first(20,4,50)+T,(1,5)
B['lane mask, overwritten, other way']=BASE+store('0')+load(20)+['v_cmp_gt_i32_e64 s80, 0, v20']+store('-1')+load(21)+['v_cmp_gt_i32_e64 s81, 0, v21']+pick(8,8,56,8,'s80',40)+pick(20,20,64,4,'s81',50)+first(8,8,40)+first(20,4,50)+T,(0,6)
B['scalar, overwritten between']=BASE+load(20)+['v_readfirstlane_b32 s80, v20']+store('0')+load(21)+['v_readfirstlane_b32 s81, v21','s_cmp_lt_i32 s80, 0']+sel(8,8,56,8)+['s_cmp_lt_i32 s81, 0']+sel(20,20,64,4)+T,(1,5)
def sload(r): return ['s_dcache_inv','s_buffer_load_dword s%d, s[24:27], 12'%r,'s_waitcnt 0']
def gload(v): return ['global_load_dword v%d, v32, s[82:83] offset:12 glc'%v,'s_waitcnt 0']
G=['s_mov_b32 s82, s24','s_and_b32 s83, s25, 0xffff','v_mov_b32_e32 v32, 0']
def lanes(sa,sb): return ['v_cmp_gt_i32_e64 s80, 0, %s'%sa,'v_cmp_gt_i32_e64 s81, 0, %s'%sb]
picks=pick(8,8,56,8,'s80',40)+pick(20,20,64,4,'s81',50)+first(8,8,40)+first(20,4,50)+T
B['s_buffer_load, lane mask']=BASE+sload(84)+['v_cmp_gt_i32_e64 s80, 0, s84']+store('0')+sload(85)+['v_cmp_gt_i32_e64 s81, 0, s85']+picks,(1,5)
B['s_buffer_load, scalar']=BASE+sload(84)+store('0')+sload(85)+['s_cmp_lt_i32 s84, 0']+sel(8,8,56,8)+['s_cmp_lt_i32 s85, 0']+sel(20,20,64,4)+T,(1,5)
B['s_buffer_load, not overwritten']=BASE+sload(84)+sload(85)+['v_cmp_gt_i32_e64 s80, 0, s84','v_cmp_gt_i32_e64 s81, 0, s85']+picks,(1,6)
B['global load, lane mask']=BASE+G+gload(20)+['v_cmp_gt_i32_e64 s80, 0, v20']+store('0')+gload(21)+['v_cmp_gt_i32_e64 s81, 0, v21']+picks,(1,5)
B['global load, other way']=BASE+G+store('0')+gload(20)+['v_cmp_gt_i32_e64 s80, 0, v20']+store('-1')+gload(21)+['v_cmp_gt_i32_e64 s81, 0, v21']+picks,(0,6)
B['global load, not overwritten']=BASE+G+gload(20)+gload(21)+['v_cmp_gt_i32_e64 s80, 0, v20','v_cmp_gt_i32_e64 s81, 0, v21']+picks,(1,6)
def rl(dst,n,t,lane): return ['v_readlane_b32 s%d, v%d, %s'%(dst+d,t+d,lane) for d in range(n)]
# each lane holds record (lane&1): T# from lane read with the first value, S# from the lane read with the second
P=['v_mbcnt_lo_u32_b32 v33, -1, 0','v_mbcnt_hi_u32_b32 v33, -1, v33','v_and_b32_e32 v33, 1, v33','v_cmp_eq_u32_e64 s80, 1, v33','s_mov_b32 s81, s80']+pick(8,8,56,8,'s80',40)+pick(20,20,64,4,'s81',50)
B['readlane, s_buffer_load']=BASE+P+store('1')+sload(84)+store('0')+sload(85)+rl(8,8,40,'s84')+rl(20,4,50,'s85')+T,(1,5)
B['readlane, not overwritten']=BASE+P+store('1')+sload(84)+sload(85)+rl(8,8,40,'s84')+rl(20,4,50,'s85')+T,(1,6)
B['readlane, global load']=BASE+G+P+store('1')+gload(20)+['v_readfirstlane_b32 s84, v20']+store('0')+gload(21)+['v_readfirstlane_b32 s85, v21']+rl(8,8,40,'s84')+rl(20,4,50,'s85')+T,(1,5)
LANE=['v_mbcnt_lo_u32_b32 v33, -1, 0','v_mbcnt_hi_u32_b32 v33, -1, v33','v_and_b32_e32 v34, 1, v33','v_cmp_eq_u32_e64 s86, 1, v34']
mv=lambda t,a,n: ['v_mov_b32_e32 v%d, s%d'%(t+d,a+d) for d in range(n)]
# odd lanes take the second T# and S#, written under EXEC behind a branch: the web starts from Phis, as main wants it
BR=LANE+mv(40,8,8)+mv(50,20,4)+['s_and_saveexec_b32 s87, s86','s_cbranch_execz skipID']+mv(40,56,8)+mv(50,64,4)+['skipID:','s_mov_b32 exec_lo, s87']
def under(load,v,dst,n,t): return load+['v_cmp_ge_u32_e64 s88, v33, v%d'%v,'s_mov_b32 exec_lo, s88']+first(dst,n,t)+['s_mov_b32 exec_lo, s87']
def under2(s,dst,n,t): return sload(s)+['v_cmp_ge_u32_e64 s88, v33, s%d'%s,'s_mov_b32 exec_lo, s88']+first(dst,n,t)+['s_mov_b32 exec_lo, s87']
B['branch, first lane, same EXEC']=BASE+G+BR+store('1')+under(gload(20),20,8,8,40)+under(gload(20),20,20,4,50)+T,(1,6)
B['branch, first lane, EXEC reloaded']=BASE+G+BR+store('1')+under(gload(20),20,8,8,40)+store('0')+under(gload(21),21,20,4,50)+T,(1,5)
B['branch, EXEC reloaded, other way']=BASE+G+BR+store('0')+under(gload(20),20,8,8,40)+store('1')+under(gload(21),21,20,4,50)+T,(0,6)
B['branch, readlane reloaded']=BASE+G+BR+store('1')+gload(20)+['v_readfirstlane_b32 s84, v20']+store('0')+gload(21)+['v_readfirstlane_b32 s85, v21']+rl(8,8,40,'s84')+rl(20,4,50,'s85')+T,(1,5)
names=[n for n in B if not os.environ.get('ONE') or os.environ['ONE'] in n]; codes=assemble([(32,[l.replace('skipID','skip%d'%i) for l in B[n][0]]) for i,n in enumerate(names)]); tag='%s/wl/rl_%d'%(w.S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(names)))
    for c in codes: h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',1)); h.write(struct.pack('<5I',0,0,0,0,0))
wide='32l' in (sys.argv[2] if len(sys.argv)>2 else '')
env=dict(os.environ,LP_NATIVE_VECTOR_WIDTH='1024' if wide else '256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=w.S+'/flip/xdg',VK_ICD_FILENAMES=sys.argv[2] if len(sys.argv)>2 else w.S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=sys.argv[1])
if not wide: env['GALLIUM_OVERRIDE_CPU_CAPS']='avx'
p=subprocess.run([w.S+'/wl/fuzzjunk',tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=300)
if p.returncode: print('exit',p.returncode,p.stderr.decode(errors='replace')[-300:])
o=open(tag+'.out','rb').read(); at=0; names4={round(texel(t,q),3):'T%d S%d'%(t,q) for t in range(2) for q in (5,6)}
print('texels',names4)
for n in names:
    if at>=len(o): print(n,'not run'); continue
    status,a0,a1,a2,a3,k=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+k].decode(errors='replace').strip(); at+=24+k; f=struct.unpack('<f',struct.pack('<I',a0))[0]
    want='T%d S%d'%B[n][1]; got='refused' if status==1 else 'device error' if status==2 else names4.get(round(f,3),'%08x'%a0)
    print('%-36s want %s got %-10s %s'%(n,want,got,'' if got==want else '<<<< '+log[-220:].replace('\n',' ')))
