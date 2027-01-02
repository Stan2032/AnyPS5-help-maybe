"""Hand-made bodies in webfuzz's own language, every selector, one line per body. usage: RAW=1 RUNNER=fuzzud python3 small.py LIBDIR [ICD]"""
import sys,os,struct,subprocess,itertools
os.environ.setdefault('RAW','1')
import webfuzz as w
from gen import assemble
import random
V=lambda t,a=0,n=None:('V',t,a,n or (8 if t<5 else 4))
L=lambda t,a=0,n=8:('L',t,a,n)
Q=lambda t,a=0,n=4:('S',t,a,n)
IF=lambda b,*x:('IF',b,list(x),[])
X=('X',0)
B={
 'S# whole V6':[L(0),Q(6),IF(0,V(6)),X],
 'S# whole V7':[L(0),Q(6),IF(0,V(7)),X],
 'S# V6, V7':[L(0),Q(6),IF(0,V(7)),IF(1,V(6)),X],
 'S# V6, V7 half':[L(0),Q(6),IF(0,V(6)),IF(1,V(7,0,2)),X],
 'S# V7 half':[L(0),Q(6),IF(1,V(7,0,2)),X],
 'S# S5, S7 half (pointers)':[L(0),Q(6),IF(0,Q(5)),IF(1,Q(7,0,2)),X],
 'T# V4, S# V6':[L(0),Q(6),IF(0,V(6)),IF(1,V(4)),X],
 'T# V4, V3, S# V6':[L(0),Q(6),IF(0,V(6)),IF(1,V(4)),IF(2,V(3)),X],
 'T# V2':[L(2),Q(6),IF(0,V(2)),X],
 'T# V4 tail, V2':[L(2),Q(6),IF(0,V(4,4,4)),IF(1,V(2)),X],
 'T# V2, V4 tail':[L(2),Q(6),IF(0,V(2)),IF(1,V(4,4,4)),X],
 'T# V4 tail, V3':[L(2),Q(6),IF(0,V(4,4,4)),IF(1,V(3)),X],
 'T# V4 tail twice, V3':[L(2),Q(6),IF(0,V(4,4,4)),IF(1,V(4,4,4)),IF(2,V(3)),X],
 'T# V4 tail twice':[L(2),Q(6),IF(0,V(4,4,4)),IF(1,V(4,4,4)),X],
 'T# L4 tail twice, L3 (pointers)':[L(2),Q(6),IF(0,L(4,4,4)),IF(1,L(4,4,4)),IF(2,L(3)),X],
 'T# V3, V4, V3':[L(2),Q(6),IF(0,V(3)),IF(1,V(4)),IF(2,V(3)),X],
}
pick=os.environ.get('ONE'); names=[n for n in B if not pick or pick in n]
P=[]
for n in names:
    g=w.Gen(random.Random(1)); g.tables=1.0; g.inline=bool(os.environ.get('INLINE')); body=B[n]; st={'n':0,'id':'s%d'%len(P)}
    lines=w.HEAD+['s_load_dwordx4 s[72:75], s[0:1], 0xc0','s_load_dwordx2 s[76:77], s[0:1], 0xd0','s_waitcnt 0','s_mov_b32 s78, s72','s_and_b32 s79, s73, 0xffff']+([] if g.inline else ['s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0'])+w.emit(g,body,st)+['s_endpgm']
    bits=max([x[1] for x in body if x[0]=='IF'])+1; runs=[]
    for v in range(1<<bits):
        sel=[0,0,v,0]; ran,used,out,kind=w.model(body,sel); runs.append((sel,0,used,out,kind))
    P.append((n,lines,runs))
codes=assemble([(32,p[1]) for p in P]); tag='%s/wl/sm_%d'%(w.S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(P)))
    for (n,l,runs),c in zip(P,codes):
        h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',len(runs)))
        for sel,z,*_ in runs: h.write(struct.pack('<5I',*sel,z))
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=w.S+'/flip/xdg',VK_ICD_FILENAMES=sys.argv[2] if len(sys.argv)>2 else w.S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=sys.argv[1])
p=subprocess.run([os.environ.get('RUNNER',w.S+'/wl/fuzzud'),tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=600)
if p.returncode: print('exit',p.returncode,p.stderr.decode(errors='replace')[-300:])
o=open(tag+'.out','rb').read(); at=0
for n,l,runs in P:
    R=[]
    for sel,z,used,out,kind in runs:
        if at>=len(o): R.append('-'); continue
        status,a0,a1,a2,a3,k=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+k].decode(errors='replace'); at+=24+k
        f=struct.unpack('<f',struct.pack('<I',a0))[0]; t=kind[0]
        R.append(t+(':REF' if status==1 else ':DEV' if status==2 else ':ok' if a0!=0xdeadbeef and abs(f-out[0])<1e-3 else ':--' if a0==0xdeadbeef else ':WRONG'))
        if pick and os.environ.get('LOG'): print(log[:600])
    print('%-34s'%n,' '.join(R))
