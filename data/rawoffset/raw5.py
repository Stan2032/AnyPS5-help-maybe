"""two branches load the same T# with s_load at a register offset: raw2.py LIBDIR..."""
import sys,os,struct,subprocess
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path[:0]=[S+'/wl']; os.environ['TABLES']='1'
import webfuzz as w
from gen import assemble
import itertools
U=itertools.count()
def body(loads,init):
    u=next(U)
    L=['s_and_b32 s73, s73, 0xffff','s_add_u32 s4, s2, 0xc0','s_add_u32 s5, s3, 0x100','s_load_dwordx4 s[8:11], s[72:73], %s'%init,'s_waitcnt 0']
    for i,(bit,off) in enumerate(loads):
        n='%d_%d'%(u,i)
        L+=['s_bitcmp1_b32 s30, %d'%bit,'s_cbranch_scc0 Lb'+n,'s_load_dwordx4 s[8:11], s[72:73], %s'%off,'s_waitcnt 0','Lb%s:'%n]
    return L+['buffer_load_dword v0, off, s[8:11], 0','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_waitcnt 0','s_endpgm']
# record 8 (1.0) is at P7+32 (s3), record 9 (2.0) at P7+64 (s2)
P=[('one branch',body([(0,'s5')],'0x100')),('same V# on two branches',body([(0,'s5'),(1,'s5')],'0x100')),('two V# on two branches',body([(0,'s4'),(1,'s5')],'0x120')),('first again',body([(0,'s5'),(1,'s4'),(2,'s5')],'0x100'))]
HEAD=w.HEAD+['s_load_dwordx4 s[72:75], s[0:1], 0xc0','s_load_dwordx2 s[76:77], s[0:1], 0xd0','s_waitcnt 0','s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0']
codes=assemble([(32,HEAD+l) for _,l in P]); sels=list(range(8)); tag='%s/wl/r2_%d'%(S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(P)))
    for c in codes:
        h.write(struct.pack('<I',len(c))+c.tobytes()+struct.pack('<I',len(sels)))
        for s in sels: h.write(struct.pack('<5I',0,0,s,0,0))
for lib in sys.argv[1:]:
    env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=lib)
    r=subprocess.run([S+'/wl/fuzzudv',tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=100); o=open(tag+'.out','rb').read(); at=0
    print(os.path.basename(lib),'rc',r.returncode)
    for name,_ in P:
        res=[]
        for s in sels:
            st,a,b,c,d,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace'); at+=24+n
            res.append(('refused '+log[log.find('EXC'):][:90].replace(chr(10),' ')) if st==1 else 'nothing'+(' FAULT' if 'fault' in log.lower() else '') if a==0xdeadbeef else '%.3f'%struct.unpack('<f',struct.pack('<I',a))[0])
        print('  %-26s'%name,' | '.join('sel%d %s'%(s,x) for s,x in zip(sels,res)))
os.unlink(tag+'.in'); os.unlink(tag+'.out')
