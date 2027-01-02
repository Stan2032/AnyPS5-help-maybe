"""run given bodies (form T, every selector) on a driver: tf_bodies.py LIBDIR < lines 'name | body'"""
import sys,os,struct,subprocess
lib=sys.argv[1]; sys.argv=['x']; sys.path.insert(0,'.')
import tabfuzz as t
Q=[l.strip().split('|') for l in sys.stdin if l.strip()]; P=[]
for i,(n,b) in enumerate(Q):
    body=eval(b); g=t.G(None,'b%d'%i); runs=[(s,t.run(body,s,{84:0,85:0,86:0})[84]) for s in range(4)]
    P.append((n,t.H+['s_mov_b32 s84, 0','s_mov_b32 s85, 0','s_mov_b32 s86, 0','v_mov_b32_e32 v30, s30','buffer_store_dword v30, off, s[24:27], 12 glc','s_waitcnt 0','s_waitcnt_vscnt null, 0']+t.ld0(88,22)+t.emit(g,body)+t.tb(84)+t.T,runs))
codes=t.assemble([(32,p[1]) for p in P]); tag='%s/wl/tb_%d'%(t.w.S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(P)))
    for p,c in zip(P,codes):
        h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',4))
        for s,_ in p[2]: h.write(struct.pack('<5I',0,0,s,0,0))
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=t.w.S+'/flip/xdg',VK_ICD_FILENAMES=t.w.S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=lib)
subprocess.run([t.w.S+'/wl/fuzzudv',tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=300); o=open(tag+'.out','rb').read(); at=0
for n,_,runs in P:
    R=[]
    for s,x in runs:
        st,a,_,_,_,k=struct.unpack_from('<6I',o,at); at+=24+k; f=struct.unpack('<f',struct.pack('<I',a))[0]
        R.append('-' if x%32 or x//32>4 else 'refused' if st==1 else 'stopped' if a==0xdeadbeef else 'right' if abs(f-t.texel(x//32,6))<1e-3 else 'WRONG')
    print('%-44s %s'%(n,' '.join(R)))
