"""Programs that reload the T# and S# registers many times, whole or in part, behind independent conditions, against a small model.
Past 64 descriptors or 512 states main refuses them; the web-limit change must give the right texel or a fault, never a wrong texel.
usage: webfuzz.py BINARY ICD SEED COUNT LIBDIR|- [only INDEX]   env STEPS=lo,hi"""
import random, struct, subprocess, sys, os, collections
S='/tmp/claude-0/s/148478877255/scratchpad'
sys.path[:0]=[S+'/fz',S+'/pf']
from gen import assemble
from ptrfuzz import texel, label, HEAD
LO,HI=map(int,os.environ.get('STEPS','4,26').split(','))
class Gen:
    def __init__(g,r): g.r=r; g.bits=0; g.samples=0; g.inline=r.random()<.4; g.parts=r.choice((.25,.5,.7)); g.junk=r.choice((0,0,.15)); g.tables=float(os.environ.get('TABLES','0'))*r.choice((0,.5,1))
    def step(g):
        r=g.r; image=r.random()<.65; k=r.random()
        if g.tables and r.random()<g.tables:
            kind=r.choice(os.environ.get('TKINDS','BV')); t=r.randrange(5) if image else r.randrange(5,8)
            if kind=='V' : t=r.choice((1,2,3,4)) if image else r.choice((6,7))
            a,n=((0,8) if r.random()<.6 else r.choice(((0,4),(4,4),(0,2)))) if image else ((0,4) if r.random()<.6 else (0,2))
            return (kind,t,a,n)
        if k<g.junk: return ('J',r.choice((8,9,12,15) if image else (20,22)))
        whole=r.random()>g.parts
        if image:
            a,n=(0,8) if whole else r.choice(((0,4),(4,4),(0,1),(0,2),(2,2),(3,1),(1,1)))
            if whole and r.random()<.12: return ('L','d',a,n)
            return ('L',r.randrange(5),a,n)
        a,n=(0,4) if whole else r.choice(((0,1),(0,2),(2,2),(1,1)))
        return ('S',r.randrange(5,8),a,n)
    def cond(g):
        b=g.bits; g.bits+=1; return b
    def program(g):
        r=g.r; body=[('L',r.randrange(5),0,8)]
        if r.random()<.5: body.append(('S',r.randrange(5,8),0,4))
        n=r.randrange(LO,HI+1)
        while n>0 and g.bits<60:
            k=r.random()
            if k<.07: body.append(('IF',g.cond(),[g.step() for _ in range(r.randrange(1,3))],[g.step() for _ in range(r.randrange(0,3))])); n-=2
            elif k<.11 and g.samples<3: body.append(('X',g.samples)); g.samples+=1
            elif k<.15: m=r.randrange(1,4); body.append(('LOOP',r.randrange(1,4),[('IF',g.cond(),[g.step()],[]) for _ in range(m)])); n-=m
            else: body.append(('IF',g.cond(),[g.step()],[])); n-=1
        body.append(('X',g.samples)); g.samples+=1
        return body
def emit(g,body,st):
    L=[]
    for n in body:
        t=n[0]
        if t in 'LS' and t!='LOOP':
            first=8 if t=='L' else 20
            if n[1]=='d': p,off='s[0:1]',0x40
            elif g.inline: q='s[60:61]' if os.environ.get('RAW') else 's[2:3]'; L+=['s_load_dwordx2 %s, s[0:1], 0x%x'%(q,0x60+8*n[1]),'s_waitcnt 0']; p,off=q,0  # s2 and s3 hold the offsets with RAW
            else: p,off='s[%d:%d]'%(40+2*n[1],41+2*n[1]),0
            a=first+n[2]; L+=['s_load_dword%s %s, %s, 0x%x'%('' if n[3]==1 else 'x%d'%n[3],'s%d'%a if n[3]==1 else 's[%d:%d]'%(a,a+n[3]-1),p,off+4*n[2]),'s_waitcnt 0']
        elif t in 'BV':
            first=(8 if n[1]<5 else 20)+n[2]; dst='s%d'%first if n[3]==1 else 's[%d:%d]'%(first,first+n[3]-1)
            byte=32*n[1]+4*n[2]; soff=(77 if n[1]%2 else 76) if t=='V' else None
            if t=='V' and os.environ.get('RAW'):
                imm=byte-(32 if n[1]%2 else 64); L+=['s_load_dword%s %s, s[78:79], s%d%s'%('' if n[3]==1 else 'x%d'%n[3],dst,3 if n[1]%2 else 2,' offset:0x%x'%imm if imm>0 else ' offset:-0x%x'%-imm if imm<0 else ''),'s_waitcnt 0']; continue
            L+=['s_buffer_load_dword%s %s, s[72:75], %s'%('' if n[3]==1 else 'x%d'%n[3],dst,'s%d'%soff if t=='V' and byte-(32 if soff==77 else 64)==0 else '0x%x'%byte if t=='B' else 's%d offset:0x%x'%(soff,byte-(32 if soff==77 else 64))),'s_waitcnt 0']
        elif t=='J': L+=['s_mov_b32 s%d, s31'%n[1]]
        elif t=='IF':
            a=label(st); b=label(st); L+=['s_bitcmp1_b32 s%d, %d'%(30+n[1]//32,n[1]%32),'s_cbranch_scc0 '+a]+emit(g,n[2],st)
            L+=(['s_branch '+b,a+':']+emit(g,n[3],st)+[b+':']) if n[3] else [a+':']
        elif t=='LOOP': a=label(st); L+=['s_mov_b32 s36, %d'%n[1],a+':']+emit(g,n[2],st)+['s_sub_u32 s36, s36, 1','s_cmp_lg_u32 s36, 0','s_cbranch_scc1 '+a]
        elif t=='X': L+=['image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], %d'%(4*n[1]),'s_waitcnt 0']
    return L
plain=lambda x: x[1] if isinstance(x,tuple) else x
def model(body,sel):
    T=[None]*8; Q=[('d',i) for i in range(4)]; ran=set(); used=set(); out={}; kinds=set(); taken=[]
    def go(b):
        for n in b:
            t=n[0]
            if t=='L': T[n[2]:n[2]+n[3]]=[(n[1],i) for i in range(n[2],n[2]+n[3])]; ran.add(n[1]); taken.append(n)
            elif t=='S': Q[n[2]:n[2]+n[3]]=[(n[1],i) for i in range(n[2],n[2]+n[3])]; ran.add(n[1]); taken.append(n)
            elif t in 'BV':
                key=(t,n[1]); taken.append(n)
                if n[1]<5: T[n[2]:n[2]+n[3]]=[(key,i) for i in range(n[2],n[2]+n[3])]
                else: Q[n[2]:n[2]+n[3]]=[(key,i) for i in range(n[2],n[2]+n[3])]
            elif t=='J': (T if n[1]<20 else Q)[n[1]-(8 if n[1]<20 else 20)]=('junk',0); taken.append(n)
            elif t=='IF': go(n[2] if sel[2+n[1]//32]>>(n[1]%32)&1 else n[3])
            elif t=='LOOP':
                for _ in range(n[1]): go(n[2])
            elif t=='X':
                o={x[0] for x in T}; q={x[0] for x in Q}; used.update(o|q)
                kinds.add('junk' if 'junk' in o|q else 'mixed' if len(o)>1 or len(q)>1 else 'whole'); out[n[1]]=None if 'junk' in o|q else texel(plain(T[0][0]),plain(Q[0][0]))
    go(body); ran.discard('d'); used={x for x in used if isinstance(x,int)}
    return ran,used,out,'junk' if 'junk' in kinds else 'mixed' if 'mixed' in kinds else 'whole'
def conds(body,out):
    for n in body:
        if n[0]=='IF': out.append((n[1],all(x[0]!='J' and not(x[0] in 'LSBV' and x[3]!=(8 if x[0]=='L' else 4)) for x in n[2]))); conds(n[2],out)
        elif n[0]=='LOOP': conds(n[2],out)
    return out
def build(seed,i):
    r=random.Random('web%d/%d'%(seed,i)); g=Gen(r); body=g.program(); st={'n':0,'id':str(i)}
    lines=HEAD+(['s_load_dwordx4 s[72:75], s[0:1], 0xc0','s_load_dwordx2 s[76:77], s[0:1], 0xd0','s_waitcnt 0','s_mov_b32 s78, s72','s_and_b32 s79, s73, 0xffff'] if g.tables else [])+([] if g.inline else ['s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0'])+emit(g,body,st)+['s_endpgm']
    C=conds(body,[]); runs=[]; seen=set()
    for k in range(6):
        d=r.choice((.15,.4,.7)); on={c for c,w in C if r.random()<d and (k%3==2 or w)}; sel=[0,0,0,0]
        for c in on: sel[2+c//32]|=1<<(c%32)
        if tuple(sel) in seen: continue
        seen.add(tuple(sel)); ran,used,out,kind=model(body,sel); every=set(range(8)); sets=[set(),every-ran]
        if used and kind=='whole': sets.append({r.choice(sorted(used))})
        for s in sets: runs.append((sel,sum(1<<x for x in s),used,out,kind))
    return body,lines,runs
if __name__=='__main__':
    binary,icd,seed,count,lib=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    only=len(sys.argv)>7; index=[int(sys.argv[7])] if only else range(count)
    P=[build(seed,i) for i in index]; codes=assemble([(32,p[1]) for p in P]); tag='%s/wl/r_%d_%d'%(S,seed,os.getpid())
    with open(tag+'.in','wb') as h:
        h.write(struct.pack('<I',len(P)))
        for (b,l,runs),c in zip(P,codes):
            h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',len(runs)))
            for sel,n,*_ in runs: h.write(struct.pack('<5I',*sel,n))
    env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=icd)
    if lib!='-': env['LD_LIBRARY_PATH']=lib
    if os.environ.get('WIDE'): env.pop('GALLIUM_OVERRIDE_CPU_CAPS'); env['LP_NATIVE_VECTOR_WIDTH']='1024'
    p=subprocess.run([os.environ.get('RUNNER',binary),tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=3000)
    if p.returncode: print('exit',p.returncode,p.stderr.decode(errors='replace')[-400:])
    o=open(tag+'.out','rb').read(); at=0; C=collections.Counter(); shown=0; R=collections.Counter(); pr=collections.defaultdict(set)
    for i,(b,l,runs) in zip(index,P):
        for k,(sel,nulls,used,out,kind) in enumerate(runs):
            if at>=len(o): C[('not run','')]+=1; continue
            status,a0,a1,a2,a3,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace').strip(); at+=24+n
            if status!=1: log=' '.join(x for x in log.split('\n') if 'more times' not in x and '[log]' not in x)
            w=[a0,a1,a2,a3]; f=[struct.unpack('<f',struct.pack('<I',x))[0] for x in w]; untouched=all(x==0xdeadbeef for x in w)
            if any(nulls>>x&1 for x in used): kind='null used'
            clean=None not in out.values() and all((x==0xdeadbeef) if s not in out else abs(y-out[s])<1e-3 for s,(x,y) in enumerate(zip(w,f)))
            if status==1: res='refused'; m=log.split('\n')[0]; R[(m[:44]+' .. '+m[m.find('descriptor web:'):][:60]) if 'descriptor web:' in m else m[:100]]+=1; pr['refused'].add(i)
            elif status==2: res='device error'
            elif 'access failed' in log: res='fault' if untouched else 'fault, but wrote'
            elif clean: res='right'
            elif untouched: res='nothing stored'
            elif kind=='junk': res='wrote (any value is legal)'
            elif None not in out.values() and all(x==0xdeadbeef or (s in out and abs(y-out[s])<1e-3) for s,(x,y) in enumerate(zip(w,f))): res='stopped part-way'
            else: res='WRONG'
            C[(kind,res)]+=1
            if os.environ.get('EACH'): print('EACH',i,k,kind.replace(' ','_'),res.replace(' ','_'),','.join('%08x'%x for x in w),sep='|')
            legal={'whole':('right','refused'),'mixed':('right','fault','nothing stored','refused'),'junk':('fault','nothing stored','refused','wrote (any value is legal)','right','fault, but wrote'),'null used':('fault','nothing stored','refused')}[kind]
            if res not in legal and shown<int(os.environ.get('SHOW','4')): shown+=1; print('!!',kind,'->',res,'program',i,'run',k,'nulls',bin(nulls),'want',out,'got',[('%08x'%x if x==0xdeadbeef else '%.3f'%y) for x,y in zip(w,f)],log[:200].replace('\n',' '))
            if only: print(k,kind,res,['%x'%x for x in sel],bin(nulls),log[:240].replace('\n',' '))
    if only: print(P[0][0]); print('\n'.join(P[0][1]))
    for k,v in sorted(C.items()): print('%7d  %-10s %s'%(v,*k))
    for k,v in R.most_common(5): print('   refusal %4d %s'%(v,k))
    print('   programs refused %d of %d'%(len(pr['refused']),len(P))); os.unlink(tag+'.in'); os.unlink(tag+'.out')
