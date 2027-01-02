"""two branches load the same T# with s_load at a register offset: raw2.py LIBDIR..."""
import sys,os,struct,subprocess
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path[:0]=[S+'/wl']; os.environ['TABLES']='1'
import webfuzz as w
from gen import assemble
def body(loads,base='s[72:73]'):
    L=['s_and_b32 s73, s73, 0xffff','s_load_dwordx8 s[8:15], s[40:41], 0x0','s_waitcnt 0']
    for i,(bit,off) in enumerate(loads):
        L+=['s_bitcmp1_b32 s30, %d'%bit,'s_cbranch_scc0 Lr%d_%d'%(id(loads)%99991,i),'s_load_dwordx8 s[8:15], %s, %s'%(base,off),'s_waitcnt 0','Lr%d_%d:'%(id(loads)%99991,i)]
    return L+['image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_waitcnt 0','s_endpgm']
P=[('one branch',[(0,'s2')]),('same T# on two branches',[(0,'s2'),(1,'s2')]),('two T# on two branches',[(0,'s2'),(1,'s3')]),('two branches, one shared load',[(0,'s2'),(1,'s2'),(1,'s2')]),('T#s on two branches, first again',[(0,'s2'),(1,'s3'),(2,'s2')]),('same T#, fixed offset',[(0,'0x40'),(1,'0x40')])]
HEAD=w.HEAD+['s_load_dwordx4 s[72:75], s[0:1], 0xc0','s_load_dwordx2 s[76:77], s[0:1], 0xd0','s_waitcnt 0','s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0']
def ifelse(a,b,n):
    return ['s_and_b32 s73, s73, 0xffff','s_bitcmp1_b32 s30, 0','s_cbranch_scc0 Le%d'%n,'s_load_dwordx8 s[8:15], s[72:73], %s'%a,'s_waitcnt 0','s_branch Lj%d'%n,'Le%d:'%n,'s_load_dwordx8 s[8:15], s[72:73], %s'%b,'s_waitcnt 0','Lj%d:'%n]+body([(7,'s2')])[-5:]
def loop(n):
    return body([])[:3]+['s_mov_b32 s36, 3','Lp%d:'%n,'s_lshr_b32 s37, s30, s36','s_bitcmp1_b32 s37, 0','s_cbranch_scc0 Lq%d'%n,'s_load_dwordx8 s[8:15], s[72:73], s2','s_waitcnt 0','Lq%d:'%n,'s_sub_u32 s36, s36, 1','s_cmp_lg_u32 s36, 0','s_cbranch_scc1 Lp%d'%n]+body([])[-5:]
P+=[('if/else, same T#',ifelse('s2','s2',1)),('if/else, two T#s',ifelse('s2','s3',2)),('in a loop',loop(3))]
codes=assemble([(32,HEAD+(body(l) if isinstance(l[0],tuple) else l)) for _,l in P]); sels=list(range(8)); tag='%s/wl/r2_%d'%(S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(P)))
    for c in codes:
        h.write(struct.pack('<I',len(c))+c.tobytes()+struct.pack('<I',len(sels)))
        for s in sels: h.write(struct.pack('<5I',0,0,s,0,0))
for lib in sys.argv[1:]:
    env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=lib)
    r=subprocess.run([S+'/wl/fuzzud',tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=100); o=open(tag+'.out','rb').read(); at=0
    print(os.path.basename(lib),'rc',r.returncode)
    for name,_ in P:
        res=[]
        for s in sels:
            st,a,b,c,d,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace'); at+=24+n
            res.append(('refused '+log[log.find('EXC'):][:90].replace(chr(10),' ')) if st==1 else 'nothing'+(' FAULT' if 'fault' in log.lower() else '') if a==0xdeadbeef else '%.3f'%struct.unpack('<f',struct.pack('<I',a))[0])
        print('  %-26s'%name,' | '.join('sel%d %s'%(s,x) for s,x in zip(sels,res)))
os.unlink(tag+'.in'); os.unlink(tag+'.out')
