"""Random programs that load T#s and S#s through pointers on branches and loops, some pointers null, against a small model.
usage: ptrfuzz.py BINARY ICD SEED COUNT [LIBDIR|-] [only INDEX]"""
import random, struct, subprocess, sys, os, collections
S='/tmp/claude-0/s/148478877255/scratchpad'
sys.path.insert(0,S+'/fz')
from gen import assemble
DIRECT='d'
MODE={'d':1,5:1,6:3,7:2}
def texel(t,s): return (10+16*(5 if t==DIRECT else t)+4*MODE[s])/255.0
class Gen:
    def __init__(self,rng):
        self.r=rng; self.labels=0; self.samples=0; self.loops=0; self.inline=rng.random()<.5; self.size=0
    def cond(self):
        r=self.r; k=r.random()
        if self.loops and k<.35: return ('loop',self.loops-1,r.randrange(1,4))
        if k<.6: return ('eq',r.randrange(0,2),r.randrange(0,3))
        if k<.85: return ('bit',2,r.randrange(0,6))
        return ('vcc',r.randrange(0,2),r.randrange(0,3))
    def load(self):
        r=self.r; k=r.random()
        if k<.5: return ('T',r.randrange(5))
        if k<.6: return ('TH',r.randrange(5),r.randrange(5))
        if k<.68: return ('D',)
        if k<.78: return ('CS',self.cond(),r.randrange(5),r.randrange(5))
        return ('S',r.randrange(5,8))
    def choice(self,depth):
        if depth==0 or self.r.random()<.25: return [('T',self.r.randrange(5))]
        return [('IF',self.cond(),self.choice(depth-1),self.choice(depth-1))]
    def block(self,depth,ready):
        r=self.r; out=[]
        for _ in range(r.randrange(1,4)):
            k=r.random()
            if k<.34: out.append(self.load())
            elif k<.62 and depth:
                out.append(('IF',self.cond(),self.block(depth-1,ready),self.block(depth-1,ready) if r.random()<.6 else []))
            elif k<.72 and depth and self.loops<2:
                d=self.loops; self.loops+=1; body=self.block(depth-1,ready); self.loops-=1
                out.append(('LOOP',d,r.randrange(1,4),body))
            elif k<.76: out.append(('EXIT',self.cond()))
            elif ready and self.samples<4:
                out.append(('X',self.samples)); self.samples+=1
        return out
    def program(self):
        r=self.r; body=[]
        k=r.random()
        if k<.35: body+=[('T',r.randrange(5))]
        elif k<.5: body+=[('D',)]
        else: body+=self.choice(r.randrange(1,3))
        body+=self.block(3,True)
        if self.samples<4: body.append(('X',self.samples)); self.samples+=1
        return body
def label(st):
    st['n']+=1; return 'L%s_%d'%(st['id'],st['n'])
def emitcond(c):
    if c[0]=='eq': return ['s_cmp_eq_u32 s%d, %d'%(28+c[1],c[2])],'scc'
    if c[0]=='bit': return ['s_bitcmp1_b32 s30, %d'%c[2]],'scc'
    if c[0]=='loop': return ['s_cmp_eq_u32 s%d, %d'%(36+c[1],c[2])],'scc'
    return ['v_mov_b32_e32 v20, %d'%c[2],'v_cmp_eq_u32_e32 vcc_lo, s%d, v20'%(28+c[1])],'vcc'
def pointer(g,k,lines):
    if g.inline: lines+=['s_load_dwordx2 s[2:3], s[0:1], 0x%x'%(0x60+8*k),'s_waitcnt 0']; return 's[2:3]'
    return 's[%d:%d]'%(40+2*k,41+2*k)
def emit(g,body,st):
    L=[]
    for n in body:
        t=n[0]
        if t=='T': p=pointer(g,n[1],L); L+=['s_load_dwordx8 s[8:15], %s, 0'%p,'s_waitcnt 0']
        elif t=='TH':
            p=pointer(g,n[1],L); L+=['s_load_dwordx4 s[8:11], %s, 0'%p,'s_waitcnt 0']
            p=pointer(g,n[2],L); L+=['s_load_dwordx4 s[12:15], %s, 0x10'%p,'s_waitcnt 0']
        elif t=='D': L+=['s_load_dwordx8 s[8:15], s[0:1], 0x40','s_waitcnt 0']
        elif t=='S': p=pointer(g,n[1],L); L+=['s_load_dwordx4 s[20:23], %s, 0'%p,'s_waitcnt 0']
        elif t=='CS':
            p=pointer(g,n[2],L); L+=['s_load_dwordx8 s[56:63], %s, 0'%p,'s_waitcnt 0']
            p=pointer(g,n[3],L); L+=['s_load_dwordx8 s[64:71], %s, 0'%p,'s_waitcnt 0']
            c,k=emitcond(n[1]); L+=c
            if k=='vcc': L+=['s_cmp_lg_u32 vcc_lo, 0']
            L+=['s_cselect_b64 s[%d:%d], s[%d:%d], s[%d:%d]'%(8+i,9+i,56+i,57+i,64+i,65+i) for i in (0,2,4,6)]
        elif t=='IF':
            a=label(st); b=label(st); c,k=emitcond(n[1]); L+=c+['s_cbranch_%s %s'%('scc0' if k=='scc' else 'vccz',a)]
            L+=emit(g,n[2],st)
            if n[3]: L+=['s_branch '+b,a+':']+emit(g,n[3],st)+[b+':']
            else: L+=[a+':']
        elif t=='LOOP':
            a=label(st); L+=['s_mov_b32 s%d, %d'%(36+n[1],n[2]),a+':']+emit(g,n[3],st)+['s_sub_u32 s%d, s%d, 1'%(36+n[1],36+n[1]),'s_cmp_lg_u32 s%d, 0'%(36+n[1]),'s_cbranch_scc1 '+a]
        elif t=='EXIT': c,k=emitcond(n[1]); L+=c+['s_cbranch_%s done%s'%('scc1' if k=='scc' else 'vccnz',st['id'])]
        elif t=='X': L+=['image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], %d'%(4*n[1]),'s_waitcnt 0']
    return L
class Exit(Exception): pass
def holds(c,sel,loop):
    if c[0]=='loop': return loop[c[1]]==c[2]
    if c[0]=='bit': return sel[2]>>c[2]&1==1
    return sel[c[1]]==c[2]
def model(body,sel,nulls):
    st={'T':[None,None],'S':'d'}; ran=set(); used=set(); out={}; loop={}
    def go(b):
        for n in b:
            t=n[0]
            if t=='T': st['T']=[n[1]]*2; ran.add(n[1])
            elif t=='TH': st['T']=[n[1],n[2]]; ran.update(n[1:])
            elif t=='D': st['T']=['d','d']
            elif t=='S': st['S']=n[1]; ran.add(n[1])
            elif t=='CS': ran.update(n[2:]); st['T']=[n[2] if holds(n[1],sel,loop) else n[3]]*2
            elif t=='IF': go(n[2] if holds(n[1],sel,loop) else n[3])
            elif t=='LOOP':
                for i in range(n[2],0,-1): loop[n[1]]=i; go(n[3])
            elif t=='EXIT':
                if holds(n[1],sel,loop): raise Exit
            elif t=='X': used.update([*st['T'],st['S']]); out[n[1]]=texel(st['T'][0],st['S'])
    try: go(body)
    except Exit: pass
    used.discard('d')
    return ran,used,out
HEAD=['s_load_dwordx4 s[28:31], s[0:1], 0','s_load_dwordx4 s[24:27], s[0:1], 0x10','s_load_dwordx4 s[20:23], s[0:1], 0x20','s_waitcnt 0','v_mov_b32_e32 v10, 0x3fb00000','v_mov_b32_e32 v11, 0']
def build(seed,i):
    r=random.Random('%d/%d'%(seed,i)); r2=random.Random('pad%d/%d'%(seed,i)); g=Gen(r); body=g.program(); st={'n':0,'id':str(i)}
    lines=['s_mov_b32 s70, 0']*(r2.choice((0,60,120,180,240,300,400,500)) if os.environ.get('PAD') else 0)+HEAD+([] if g.inline else ['s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0'])+emit(g,body,st)+['done%d:'%i,'s_endpgm']
    runs=[]; seen=set()
    for _ in range(5):
        sel=[r.randrange(3),r.randrange(3),r.randrange(64),0]
        if tuple(sel) in seen: continue
        seen.add(tuple(sel)); ran,used,out=model(body,sel,0); every=set(range(8))
        sets=[set(),every-ran]
        if used: sets.append({r.choice(sorted(used))}); sets.append(every-used)
        for s in sets: runs.append((sel,sum(1<<k for k in s),ran,used,out))
    return body,lines,runs
if __name__=='__main__':
    binary,icd,seed,count=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); lib=sys.argv[5] if len(sys.argv)>5 else '-'
    index=[int(sys.argv[7])] if len(sys.argv)>7 else range(count)
    P=[build(seed,i) for i in index]; codes=assemble([(32,p[1]) for p in P]); tag='%s/pf/r_%d_%d'%(S,seed,os.getpid())
    with open(tag+'.in','wb') as h:
        h.write(struct.pack('<I',len(P)))
        for (b,l,runs),c in zip(P,codes):
            h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',len(runs)))
            for sel,n,*_ in runs: h.write(struct.pack('<5I',*sel,n))
    env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=icd)
    if lib!='-': env['LD_LIBRARY_PATH']=lib
    p=subprocess.run([binary,tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=3000)
    if p.returncode: print('exit',p.returncode,p.stderr.decode(errors='replace')[-400:])
    o=open(tag+'.out','rb').read(); at=0; C=collections.Counter(); shown=0; refusal=collections.Counter(); byprog={}
    for i,(b,l,runs) in zip(index,P):
        for k,(sel,nulls,ran,used,out) in enumerate(runs):
            if at>=len(o): C['not run']+=1; continue
            status,a0,a1,a2,a3,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace').strip(); at+=24+n
            if status!=1: log=' '.join(x for x in log.split('\n') if 'more times' not in x and '[log]' not in x)
            w=[a0,a1,a2,a3]; f=[struct.unpack('<f',struct.pack('<I',x))[0] for x in w]; bad={x for x in range(8) if nulls>>x&1}
            clean=all((x==0xdeadbeef) if s not in out else abs(y-out[s])<1e-3 for s,(x,y) in enumerate(zip(w,f))); untouched=all(x==0xdeadbeef for x in w)
            kind='mapped' if not bad&ran else 'null used' if bad&used else 'null run, unused'
            if status==1: res='refused'; refusal[log.split('\n')[0][:110]]+=1; byprog.setdefault(log.split('\n')[0][:60],set()).add(i)
            elif status==2: res='device error'
            elif 'access failed' in log: res='fault' if untouched else 'fault, but wrote'
            elif clean: res='right'
            elif untouched: res='nothing stored'
            else: res='WRONG'
            if not nulls: kind='no null at all'
            C[(kind,res)]+=1
            if kind=='null used' and res=='WRONG': C['missed fault (program %d run %d)'%(i,k)]+=1
            expect={'no null at all':('right','refused'),'mapped':('right','refused'),'null used':('fault','nothing stored','refused'),'null run, unused':('right','fault','nothing stored','refused')}[kind]
            if res not in expect and shown<int(os.environ.get('SHOW','6')): shown+=1; print('!!',kind,'->',res,'program',i,'run',k,'sel',sel,'nulls',sorted(bad),'ran',sorted(ran),'used',sorted(used),'want',{s:round(v,3) for s,v in out.items()},'got',[('%08x'%x if x==0xdeadbeef else '%.3f'%y) for x,y in zip(w,f)],log[:170].replace('\n',' '))
            if len(sys.argv)>7: print(k,kind,res,'sel',sel,'nulls',sorted(bad),log[:200].replace('\n',' '))
    if len(sys.argv)>7:
        print(P[0][0]); print('\n'.join(P[0][1]))
    for k,v in sorted(C.items(),key=str): print('%7d  %s'%(v,k if isinstance(k,str) else '%-18s %s'%k))
    for k,v in refusal.most_common(4): print('   refusal %4d %s'%(v,k))
    for k,v in byprog.items(): print('   programs',sorted(v)[:12],k)
    os.unlink(tag+'.in'); os.unlink(tag+'.out')
