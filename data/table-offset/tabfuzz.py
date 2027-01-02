"""Random offsets into a T#/S# table: loads, shifts, adds, branches, selects, loops. The model gives the record each selector reads.
usage: tabfuzz.py LIBDIR SEED COUNT [INDEX]   env EACH=1 prints every run for pairing, ICD=, WIDE=1"""
import sys,os,struct,subprocess,random,collections
src=open('/tmp/claude-0/s/148478877255/scratchpad/wl/tabs8.py').read(); exec(src[:src.index('\nB={')])
M32=0xffffffff; A,B,C=84,85,86
class G:
    def __init__(s,r,tag): s.r=r; s.n=0; s.tag=tag; s.loops=0
    def lab(s): s.n+=1; return '%s_%d'%(s.tag,s.n)
    def atom(s,reg):
        k=s.r.random()
        if k<.7: return [('L',reg,s.r.randrange(5)),('SH',reg,s.r.choice('lm'))]
        return [('K',reg,32*s.r.randrange(5))]
    def step(s,reg,depth):
        k=s.r.random(); other=s.r.choice([x for x in (A,B,C) if x!=reg]); f=s.r.choice(('u','u','u','i','n','c'))
        if k<.45: return [('AI',reg,(32*s.r.choice((1,1,2,3,-1,-1,-2)))&M32,f)]
        if k<.52: return [('AI',reg,s.r.choice((16,8,4)),f)]
        if k<.66: return s.atom(other)+[('AR',reg,other,f)]
        if k<.76: return s.atom(other)+[('CS',s.r.randrange(4),reg,other)]
        if k<.93 and depth: return [('IF',s.r.randrange(4),s.block(reg,depth-1),s.block(reg,depth-1) if s.r.random()<.6 else [])]
        if depth and s.loops<1: s.loops+=1; return [('LOOP',s.r.randrange(1,4),s.step(reg,0))]
        return [('AI',reg,32,f)]
    def block(s,reg,depth):
        o=s.atom(reg) if s.r.random()<.35 else []
        for _ in range(s.r.choice((0,1,1,2))): o+=s.step(reg,depth)
        return o
    def program(s):
        o=s.atom(A)
        for _ in range(s.r.choice((1,1,2,2,3))): o+=s.step(A,2)
        return o
def emit(g,body):
    o=[]
    for n in body:
        k=n[0]
        if k=='L': o+=store(n[2])+ld0(n[1],20)
        elif k=='SH': o+=['s_lshl_b32 s%d, s%d, 5'%(n[1],n[1]) if n[2]=='l' else 's_mul_i32 s%d, s%d, 32'%(n[1],n[1])]
        elif k=='K': o+=['s_mov_b32 s%d, 0x%x'%(n[1],n[2])]
        elif k in('AI','AR'):
            x='0x%x'%n[2] if k=='AI' else 's%d'%n[2]; r=n[1]
            if n[3] in 'ui': o+=['s_add_%s32 s%d, s%d, %s'%(n[3],r,r,x)]
            else: o+=['v_mov_b32_e32 v21, s%d'%r,('v_add_nc_u32_e32 v21, %s, v21'%x) if n[3]=='n' else 'v_add_co_u32 v21, vcc_lo, %s, v21'%x,'v_readfirstlane_b32 s%d, v21'%r]
        elif k=='CS': o+=['s_bitcmp1_b32 s%d, %d'%(30 if n[1]<2 else 88,n[1]&1),'s_cselect_b32 s%d, s%d, s%d'%(n[2],n[2],n[3])]
        elif k=='IF':
            a=g.lab(); o+=['s_bitcmp1_b32 s%d, %d'%(30 if n[1]<2 else 88,n[1]&1),'s_cbranch_scc0 e'+a]+emit(g,n[2])+['s_branch f'+a,'e%s:'%a]+emit(g,n[3])+['f%s:'%a]
        elif k=='LOOP':
            a=g.lab(); o+=['s_mov_b32 s89, %d'%n[1],'l%s:'%a]+emit(g,n[2])+['s_sub_u32 s89, s89, 1','s_cmp_lg_u32 s89, 0','s_cbranch_scc1 l'+a]
    return o
def run(body,sel,v):
    for n in body:
        k=n[0]
        if k=='L': v[n[1]]=n[2]
        elif k=='SH': v[n[1]]=v[n[1]]*32&M32
        elif k=='K': v[n[1]]=n[2]
        elif k=='AI': v[n[1]]=(v[n[1]]+n[2])&M32
        elif k=='AR': v[n[1]]=(v[n[1]]+v[n[2]])&M32
        elif k=='CS':
            if not sel>>(n[1]&1)&1: v[n[2]]=v[n[3]]
        elif k=='IF': run(n[2] if sel>>(n[1]&1)&1 else n[3],sel,v)
        elif k=='LOOP':
            for _ in range(n[1]): run(n[2],sel,v)
    return v
def build(seed,i):
    for t in range(1000):
        r=random.Random('tab%d/%d/%d'%(seed,i,t)); g=G(r,'%d'%i); body=g.program(); form=r.choice(('T','T','Ti','H','raw','rawH','S','TS')); add0=32*r.randrange(1,3) if form=='Ti' else 0; runs=[]
        for sel in range(4):
            x=run(body,sel,{A:0,B:0,C:0})[A]+add0
            if x%32 or x//32>(2 if form in('S','TS') else 4): continue
            runs.append((sel,(1,x//32+5) if form=='S' else (x//32,x//32+5) if form=='TS' else (x//32,6)))
        if runs: break
    fin={'T':lambda:tb(A),'Ti':lambda:tb(A,add0),'H':lambda:T4(A,0,8)+T4(A,16,12),'raw':lambda:rt(A),'rawH':lambda:R4(A,0,8)+R4(A,16,12),'S':lambda:tb(90)+sb(A,0xa0),'TS':lambda:tb(A)+sb(A,0xa0)}[form]()
    lines=H+['s_mov_b32 s84, 0','s_mov_b32 s85, 0','s_mov_b32 s86, 0','s_mov_b32 s90, 32','v_mov_b32_e32 v30, s30','buffer_store_dword v30, off, s[24:27], 12 glc','s_waitcnt 0','s_waitcnt_vscnt null, 0']+ld0(88,22)+emit(g,body)+fin+T
    return body,form,lines,runs
if __name__=='__main__':
    lib,seed,count=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); index=[int(sys.argv[4])] if len(sys.argv)>4 else range(count)
    P=[build(seed,i) for i in index]; codes=assemble([(32,p[2]) for p in P]); tag='%s/wl/tf_%d_%d'%(w.S,seed,os.getpid())
    with open(tag+'.in','wb') as h:
        h.write(struct.pack('<I',len(P)))
        for p,c in zip(P,codes):
            h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',len(p[3])))
            for sel,_ in p[3]: h.write(struct.pack('<5I',0,0,sel,0,0))
    env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=w.S+'/flip/xdg',VK_ICD_FILENAMES=os.environ.get('ICD',w.S+'/mesa/lvp26.2.6.json'),LD_LIBRARY_PATH=lib)
    if os.environ.get('WIDE'): env.pop('GALLIUM_OVERRIDE_CPU_CAPS'); env['LP_NATIVE_VECTOR_WIDTH']='1024'
    p=subprocess.run([w.S+'/wl/fuzzudv',tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=3000)
    if p.returncode: print('exit',p.returncode,p.stderr.decode(errors='replace')[-400:])
    o=open(tag+'.out','rb').read(); at=0; N=collections.Counter(); R=collections.Counter(); shown=0
    for i,(body,form,l,runs) in zip(index,P):
        for sel,(t,q) in runs:
            if at>=len(o): N['not run']+=1; continue
            status,a0,a1,a2,a3,k=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+k].decode(errors='replace').strip(); at+=24+k; f=struct.unpack('<f',struct.pack('<I',a0))[0]
            res='refused' if status==1 else 'device' if status==2 else 'stopped' if a0==0xdeadbeef else 'right' if abs(f-texel(t,q))<1e-3 else 'WRONG'
            N[res]+=1
            if status==1: R[log.split('\n')[0][:90]]+=1
            if os.environ.get('EACH'): print('EACH|%d|%d|%s|%s'%(i,sel,form,res))
            if res in('WRONG','stopped','device') and shown<int(os.environ.get('SHOW','4')): shown+=1; print('!!',res,'program',i,'sel',sel,form,'want T%d S%d'%(t,q),'got %.3f'%f,body,log[-160:].replace('\n',' '))
    if len(sys.argv)>4: print(P[0][0],P[0][1]); print('\n'.join(P[0][2]))
    print(dict(N)); [print('   refusal %4d %s'%(v,k)) for k,v in R.most_common(5)]
