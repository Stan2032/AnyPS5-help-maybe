"""For programs with a mixed run that came out right: is each mixed image read alone accepted by the base build (so below the limit)?"""
import os,sys,struct,subprocess
S='/tmp/claude-0/s/148478877255/scratchpad'; os.environ['TABLES']='0'; sys.argv=['x']
import webfuzz as w
from gen import assemble
progs=[(11,29),(11,58),(12,16),(12,35),(13,9),(15,0),(15,28),(15,9)]
def keep(body,n):
    out=[]
    for x in body:
        if x[0]=='X':
            if x[1]==n: out.append(x)
        elif x[0]=='IF': out.append((x[0],x[1],keep(x[2],n),keep(x[3],n)))
        elif x[0]=='LOOP': out.append((x[0],x[1],keep(x[2],n)))
        else: out.append(x)
    return out
def xs(body):
    for x in body:
        if x[0]=='X': yield x[1]
        elif x[0]=='IF': yield from xs(x[2]); yield from xs(x[3])
        elif x[0]=='LOOP': yield from xs(x[2])
right={}
for s in (11,12,13,15):
    for l in open(f'each_web3_{s}.txt'):
        if l.startswith('EACH'):
            _,i,k,kind,res,_w=l.rstrip().split('|')
            if kind=='mixed' and res=='right': right.setdefault((s,int(i)),[]).append(int(k))
jobs=[]
for s,i in progs:
    body,lines,runs=w.build(s,i)
    for n in sorted(set(xs(body))):
        one=keep(body,n); mixed=[k for k in right[(s,i)] if w.model(one,runs[k][0])[3]=='mixed' and w.model(one,runs[k][0])[2]]
        start=lines.index(w.emit(w.Gen(__import__('random').Random(0)),body,{'n':0,'id':str(i)})[0]) if False else None
        r=__import__('random').Random('web%d/%d'%(s,i)); g=w.Gen(r); g.program(); st={'n':0,'id':'%d_%d_%d'%(s,i,n)}
        code=w.HEAD+([] if g.inline else ['s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0'])+w.emit(g,one,st)+['s_endpgm']
        jobs.append((s,i,n,len(mixed),len(right[(s,i)]),code,runs[right[(s,i)][0]][0]))
codes=assemble([(32,j[5]) for j in jobs]); tag='%s/wl/ms_%d'%(S,os.getpid())
with open(tag+'.in','wb') as h:
    h.write(struct.pack('<I',len(jobs)))
    for j,c in zip(jobs,codes): h.write(struct.pack('<I',len(c))+c.tobytes()+struct.pack('<I',1)+struct.pack('<5I',*j[6],0))
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=S+'/mesa/lvp26.2.6.json',LD_LIBRARY_PATH=S+'/wv/p3_fix')
p=subprocess.run([S+'/lc/p4_bin/agc_driver_fuzz_pointers_tests',tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=300); print('rc',p.returncode)
o=open(tag+'.out','rb').read(); at=0
for s,i,n,mixed,total,_,sel in jobs:
    st,a,b,c,d,m=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+m].decode(errors='replace'); at+=24+m
    print(f'seed {s} program {i} read {n}: mixed in {mixed} of {total} right runs; alone on the base:','REFUSED '+log[log.find("descriptor web:"):][:60].replace(chr(10),' ') if st==1 else 'accepted')
os.unlink(tag+'.in'); os.unlink(tag+'.out')
