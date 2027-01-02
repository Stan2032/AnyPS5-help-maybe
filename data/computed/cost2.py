"""Seconds to compile and run one program with K whole or partial reloads and X image samples after them. usage: cost.py LIBDIR K X [images]"""
import sys,struct,subprocess,os,time
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path[:0]=[S+'/wl',S+'/pf',S+'/fz']
import random,webfuzz as w
from gen import assemble
lib,K,X=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(7); g=w.Gen(r); g.inline=False
kind=sys.argv[4]; st={'n':0,'id':'c'}; g.inline=False
lines=w.HEAD+['s_load_dwordx4 s[72:75], s[0:1], 0xc0','s_waitcnt 0','s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0','s_and_b32 s76, s30, 0','s_load_dwordx8 s[8:15], s[40:41], 0x0','s_waitcnt 0','s_load_dwordx4 s[20:23], s[52:53], 0x0','s_waitcnt 0']
for k in range(K):
    b=k%62; load='s_buffer_load_dwordx8 s[8:15], s[72:75], s76 offset:0x%x'%(32*k) if kind=='V' else 's_load_dwordx8 s[8:15], s[40:41], 0x%x'%(32*k)
    lines+=['s_bitcmp1_b32 s%d, %d'%(30+b//32,b%32),'s_cbranch_scc0 k%d'%k,load,'s_waitcnt 0','k%d:'%k]
lines+=w.emit(g,[('X',x%4) for x in range(X)],st)+['s_endpgm']
code=assemble([(32,lines)])[0]; tag='%s/wl/c_%d'%(S,os.getpid())
with open(tag+'.in','wb') as h: h.write(struct.pack('<I',1)+struct.pack('<I',len(code))+code.tobytes()+struct.pack('<I',1)+struct.pack('<5I',0,0,0,0,0))
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=lib,PF_LOG='',APS5_DUMP_SPIRV='all')
import tempfile; d=tempfile.mkdtemp(dir=S+'/wl')
t=time.time(); subprocess.run([S+'/lc/p4_bin/agc_driver_fuzz_pointers_tests',tag+'.in',tag+'.out'],env=env,cwd=d,capture_output=True,timeout=1000); t=time.time()-t
o=open(tag+'.out','rb').read(); status,*a,n=struct.unpack_from('<6I',o,0); log=o[24:24+n].decode(errors='replace').split('\n')
size=[os.path.getsize(d+'/'+f)//4 for f in os.listdir(d) if f.endswith('.spv')]
print(f"{lib.split('/')[-1]:10s} reloads {K:4d} samples {X:3d} code {len(code):5d} dwords: {t:6.2f} s, SPIR-V words {size}, status {status} {(log[0] or ' ')[:60]}{'..'+log[0][log[0].find('descriptor web:'):][:60] if 'descriptor web:' in log[0] else ''}")
