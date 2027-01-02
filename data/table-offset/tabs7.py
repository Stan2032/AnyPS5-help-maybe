"""The offset of a T#/S# table read is loaded from memory, overwritten, loaded again. Every selector; want = value of the record each load names at its time.
usage: offs.py LIBDIR [RUNNER]"""
import sys,os,struct,subprocess
import webfuzz as w
from gen import assemble
from ptrfuzz import texel
ld=lambda r,p,o=0,n=8:'s_load_dwordx%d s[%d:%d], s[%d:%d], 0x%x'%(n,r,r+n-1,40+2*p,41+2*p,o)
H=w.HEAD+['s_load_dwordx4 s[72:75], s[0:1], 0xc0','s_waitcnt 0','s_mov_b32 s78, s72','s_and_b32 s79, s73, 0xffff','s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0',ld(8,0),ld(20,6,0,4),'s_waitcnt 0','s_mov_b32 s82, s24','s_and_b32 s83, s25, 0xffff','v_mov_b32_e32 v32, 0']
T=['image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_waitcnt 0','s_endpgm']
store=lambda x:['v_mov_b32_e32 v30, 0x%x'%x,'buffer_store_dword v30, off, s[24:27], 12 glc','s_waitcnt 0','s_waitcnt_vscnt null, 0']
load=lambda s,v:['global_load_dword v%d, v32, s[82:83] offset:12 glc'%v,'s_waitcnt 0','v_readfirstlane_b32 s%d, v%d'%(s,v),'s_lshl_b32 s%d, s%d, 5'%(s,s)]
def iff(b,i,body): return ['s_bitcmp1_b32 s30, %d'%b,'s_cbranch_scc0 k%d_%d'%(i,b)]+body+['k%d_%d:'%(i,b)]
tb=lambda s,o=0:['s_buffer_load_dwordx8 s[8:15], s[72:75], s%d%s'%(s,' offset:0x%x'%o if o else ''),'s_waitcnt 0']
sb=lambda s,o=0:['s_buffer_load_dwordx4 s[20:23], s[72:75], s%d%s'%(s,' offset:0x%x'%o if o else ''),'s_waitcnt 0']
rt=lambda s:['s_load_dwordx8 s[8:15], s[78:79], s%d'%s,'s_waitcnt 0']
T4=lambda s,o,d:['s_buffer_load_dwordx4 s[%d:%d], s[72:75], s%d offset:0x%x'%(d,d+3,s,o),'s_waitcnt 0']
R4=lambda s,o,d:['s_load_dwordx4 s[%d:%d], s[78:79], s%d offset:0x%x'%(d,d+3,s,o),'s_waitcnt 0']
def vt(v,d,off,n=4): return ['buffer_load_dwordx%d v[%d:%d], v%d, s[72:75], 0 offen offset:%d'%(n,d,d+n-1,v,off),'s_waitcnt 0']
def rf(d,v,n): return ['v_readfirstlane_b32 s%d, v%d'%(d+k,v+k) for k in range(n)]
vl=lambda v:['global_load_dword v%d, v32, s[82:83] offset:12 glc'%v,'s_waitcnt 0','v_lshlrev_b32_e32 v%d, 5, v%d'%(v,v)]
ife=lambda i,a,b:['s_bitcmp1_b32 s30, 0','s_cbranch_scc0 e%d'%i]+a+['s_branch f%d'%i,'e%d:'%i]+b+['f%d:'%i]
X2=['image_sample_lz v[4:7], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0']
ld0=lambda s,v:['global_load_dword v%d, v32, s[82:83] offset:12 glc'%v,'s_waitcnt 0','v_readfirstlane_b32 s%d, v%d'%(s,v)]
sh=lambda s:['s_lshl_b32 s%d, s%d, 5'%(s,s)]
im=lambda s,x:['s_mov_b32 s%d, 0x%x'%(s,x)]
bt='s_bitcmp1_b32 s30, 0'
W=lambda s:(1 if s&1 else 2,6)
SEL=['s_bitcmp1_b32 s30, 0','s_cselect_b32 s84, 32, 64']
# a condition only the shader knows: selector stored, loaded back
cnd=['v_mov_b32_e32 v30, s30','buffer_store_dword v30, off, s[24:27], 12 glc','s_waitcnt 0','s_waitcnt_vscnt null, 0']+ld0(86,22)
lb=lambda i,a,b:['s_bitcmp1_b32 s86, 0','s_cbranch_scc0 e%d'%i]+a+['s_branch f%d'%i,'e%d:'%i]+b+['f%d:'%i]
LP=lambda i,first,step,end,body:['s_mov_b32 s84, %d'%first,'l%d:'%i]+body+X2+['s_add_u32 s84, s84, %d'%step,'s_cmp_lg_u32 s84, %d'%end,'s_cbranch_scc1 l%d'%i]
LI=lambda i,first,step,end,body:['s_mov_b32 s84, %d'%first,'l%d:'%i]+body+X2+['s_add_i32 s84, s84, %d'%step,'s_cmp_lg_u32 s84, %d'%end,'s_cbranch_scc1 l%d'%i]
T85=['s_lshl_b32 s85, s84, 5']
add=lambda d,s,x:['s_add_u32 s%d, s%d, 0x%x'%(d,s,x)]
vl2=lambda v:['global_load_dword v%d, v32, s[82:83] offset:12 glc'%v,'s_waitcnt 0','v_lshlrev_b32_e32 v%d, 5, v%d'%(v,v)]
B={
 'raw, straight, s_add_u32':(lambda i:store(0)+load(84,20)+add(84,84,0x40)+rt(84),lambda s:(2,6)),
 'raw, straight, s_add_i32':(lambda i:store(0)+load(84,20)+['s_add_i32 s84, s84, 0x40']+rt(84),lambda s:(2,6)),
 'S#, straight, s_add_u32':(lambda i:store(1)+load(84,20)+tb(84)+add(85,84,0xa0)+sb(85),lambda s:(1,6)),
 'S# and T# by one added offset':(lambda i:store(0)+load(84,20)+add(85,84,0x20)+tb(85)+sb(85,0xa0),lambda s:(1,6)),
 'halves, second at an added offset':(lambda i:store(1)+load(84,20)+add(85,84,0x10)+T4(84,0,8)+T4(85,0,12),lambda s:(1,6)),
 'halves, both at added offsets':(lambda i:store(0)+load(84,20)+add(85,84,0x20)+add(86,85,0x10)+T4(85,0,8)+T4(86,0,12),lambda s:(1,6)),
 'halves, wrong distance (must be refused)':(lambda i:store(1)+load(84,20)+add(85,84,0x30)+T4(84,0,8)+T4(85,0,12),lambda s:(1,6)),
 'v_add_co_u32, then first lane':(lambda i:store(0)+vl2(20)+['v_add_co_u32 v20, vcc_lo, 0x40, v20','v_readfirstlane_b32 s84, v20']+tb(84),lambda s:(2,6)),
 'add before the shift':(lambda i:store(0)+ld0(84,20)+add(84,84,2)+sh(84)+tb(84),lambda s:(2,6)),
 'two adds after the shift':(lambda i:store(0)+load(84,20)+add(84,84,0x20)+add(84,84,0x20)+tb(84),lambda s:(2,6)),
 'x*32 + x*64 (stride 96)':(lambda i:store(1)+ld0(84,20)+['s_lshl_b32 s85, s84, 5','s_lshl_b32 s86, s84, 6','s_add_u32 s84, s85, s86']+tb(84),lambda s:(3,6)),
 'x*32 + y*32':(lambda i:store(1)+ld0(84,20)+store(2)+ld0(85,21)+['s_lshl_b32 s84, s84, 5','s_lshl_b32 s85, s85, 5','s_add_u32 s84, s84, s85']+tb(84),lambda s:(3,6)),
 's_lshl5? add: s_lshl4_add_u32 twice':(lambda i:store(1)+ld0(84,20)+['s_lshl1_add_u32 s84, s84, 0','s_lshl4_add_u32 s84, s84, 0x20']+tb(84),lambda s:(2,6)),
 'minus 32 by s_add_u32 (wraps)':(lambda i:store(3)+load(84,20)+['s_add_u32 s84, s84, 0xffffffe0']+tb(84),lambda s:(2,6)),
 'joined, minus 32 on one path':(lambda i:store(2)+load(84,20)+ife(i,['s_add_u32 s84, s84, 0xffffffe0'],['s_nop 0'])+tb(84),W),
 'clamped add is not an add':(lambda i:store(0)+vl2(20)+['v_add_co_u32 v20, vcc_lo, 0x40, v20 clamp','v_readfirstlane_b32 s84, v20']+tb(84),lambda s:(2,6)),
}
names=[n for n in B if not os.environ.get('ONE') or os.environ['ONE'] in n]; codes=assemble([(32,H+B[n][0](i)+T) for i,n in enumerate(names)]); tag='%s/wl/t7_%d'%(w.S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(names)))
    for c in codes:
        h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',4))
        for v in range(4): h.write(struct.pack('<5I',0,0,v,0,0))
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=w.S+'/flip/xdg',VK_ICD_FILENAMES=w.S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=sys.argv[1])
p=subprocess.run([sys.argv[2] if len(sys.argv)>2 else w.S+'/wl/fuzzudv',tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=300)
if p.returncode: print('exit',p.returncode,p.stderr.decode(errors='replace')[-300:])
o=open(tag+'.out','rb').read(); at=0; nm={round(texel(t,q),3):'T%d S%d'%(t,q) for t in range(5) for q in (5,6,7)}
for n in names:
    R=[]; L=''
    for v in range(4):
        if at>=len(o): R.append('-'); continue
        status,a0,a1,a2,a3,k=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+k].decode(errors='replace').strip(); at+=24+k; f=struct.unpack('<f',struct.pack('<I',a0))[0]
        want='T%d S%d'%B[n][1](v); got='refused' if status==1 else 'device' if status==2 else 'fault/none' if a0==0xdeadbeef else nm.get(round(f,3),'%08x'%a0); R.append('ok' if got==want else '%s<>%s%s'%(want,got,'  <<<WRONG' if got.startswith('T') else ''))
        if status==1: L=(log if os.environ.get('FULL') else log[-110:]).replace('\n',' ')
    print('%-43s %s %s'%(n,' | '.join(R),L))
