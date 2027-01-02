"""hand-written bodies through the same runner: hand.py LIBDIR"""
import sys,os,struct,subprocess
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path[:0]=[S+'/wl']; os.environ['TABLES']='1'
import random,webfuzz as w
from gen import assemble
L=lambda t,a=0,n=8:('L',t,a,n); Q=lambda t,a=0,n=4:('S',t,a,n); V=lambda t,a=0,n=None:('V',t,a,n or (8 if t<5 else 4)); B=lambda t,a=0,n=None:('B',t,a,n or (8 if t<5 else 4)); IF=lambda c,*b:('IF',c,list(b),[])
bodies={'T# V always':[V(1),('X',0)],'T# V then other T# on a branch':[V(1),IF(0,L(2)),('X',0)],'T# V on a branch':[L(0),IF(0,V(1)),('X',0)],'T# B on a branch':[L(0),IF(0,B(1)),('X',0)],'S# V always':[L(0),V(6),('X',0)],'S# V on a branch':[L(0),IF(0,V(6)),('X',0)],'S# B on a branch':[L(0),IF(0,B(6)),('X',0)],'T# V on a branch, used twice':[L(0),IF(0,V(1)),('X',0),('X',1)],'T# V, half reloaded':[L(0),IF(0,V(1)),IF(1,('V',2,0,4)),('X',0)],'same V on two branches':[L(0),IF(0,V(1)),IF(1,V(1)),('X',0)],'V, then its second half':[L(0),IF(0,V(1)),IF(1,('V',2,4,4)),('X',0)],'70 V, past the limit':[L(0)]+[IF(2+k%60,V(1+k%4)) for k in range(70)]+[('X',0)],'two V on branches':[L(0),IF(0,V(1)),IF(1,V(2)),('X',0)]}
if os.environ.get('ONE'): bodies={k:v for k,v in bodies.items() if k==os.environ['ONE']}
g=w.Gen(random.Random(1)); g.inline=False; P=[]
for name,b in bodies.items():
    st={'n':0,'id':'h%d'%len(P)}; lines=w.HEAD+['s_load_dwordx4 s[72:75], s[0:1], 0xc0','s_load_dwordx2 s[76:77], s[0:1], 0xd0','s_waitcnt 0','s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0']+w.emit(g,b,st)+['s_endpgm']
    P.append((name,b,lines,[(s,)+w.model(b,s) for s in ([0,0,0,0],[0,0,1,0],[0,0,3,0])]))
codes=assemble([(32,p[2]) for p in P]); tag='%s/wl/h_%d'%(S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(P)))
    for p,c in zip(P,codes):
        h.write(struct.pack('<I',len(c))+c.tobytes()+struct.pack('<I',3))
        for s,*_ in p[3]: h.write(struct.pack('<5I',*s,0))
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=sys.argv[1])
r=subprocess.run([os.environ.get('RUNNER',S+'/wl/fuzzweb'),tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=100); o=open(tag+'.out','rb').read(); at=0
for name,b,_,runs in P:
    res=[]
    for s,ran,used,out,kind in runs:
        st,a,_1,_2,_3,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace'); at+=24+n
        got=(a,_1,_2,_3); f=lambda v:struct.unpack('<f',struct.pack('<I',v))[0]
        res.append('refused' if st==1 else 'nothing' if all(got[k]==0xdeadbeef for k in out) else 'right' if all(got[k]!=0xdeadbeef and out[k] is not None and abs(f(got[k])-out[k])<1e-3 for k in out) else 'WRONG'); why=log
        if st==1: res[-1]+=' '+log[:330]+log[log.find('descriptor web:'):][:110]
    print('%-32s'%name,' | '.join(res))
os.unlink(tag+'.in'); os.unlink(tag+'.out')
