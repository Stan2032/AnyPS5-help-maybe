"""Shrink a random pointer program while the recompiler still reports TEXT. usage: reduce.py BINARY ICD SEED INDEX TEXT [LIBDIR|-]"""
import sys, os, random, struct, subprocess
S='/tmp/claude-0/s/148478877255/scratchpad'
sys.path.insert(0,S+'/pf')
import ptrfuzz as P
binary,icd,seed,index,text=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; lib=sys.argv[6] if len(sys.argv)>6 else '-'
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=icd)
if lib!='-': env['LD_LIBRARY_PATH']=lib
def lines(body,inline,i):
    g=type('G',(),{'inline':inline})(); st={'n':0,'id':str(i)}
    return P.HEAD+([] if inline else ['s_load_dwordx16 s[40:55], s[0:1], 0x60','s_waitcnt 0'])+P.emit(g,body,st)+['done%d:'%i,'s_endpgm']
def fails(cands):
    codes=P.assemble([(32,lines(b,inl,i)) for i,(b,inl) in enumerate(cands)]); tag='%s/pf/red_%d'%(S,os.getpid())
    with open(tag+'.in','wb') as h:
        h.write(struct.pack('<I',len(codes)))
        for c in codes: h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',1)); h.write(struct.pack('<5I',0,0,0,0,0))
    subprocess.run([binary,tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=900); o=open(tag+'.out','rb').read(); at=0; r=[]
    for _ in codes:
        if at>=len(o): r.append(False); continue
        st,a,b,c,d,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace'); at+=24+n; r.append(st==1 and text in log)
    return r
def smaller(body):
    for i,n in enumerate(body):
        yield body[:i]+body[i+1:]
        if n[0]=='IF':
            yield body[:i]+n[2]+body[i+1:]; yield body[:i]+n[3]+body[i+1:]
            for x in smaller(n[2]): yield body[:i]+[('IF',n[1],x,n[3])]+body[i+1:]
            for x in smaller(n[3]): yield body[:i]+[('IF',n[1],n[2],x)]+body[i+1:]
            if n[1]!=('eq',0,1): yield body[:i]+[('IF',('eq',0,1),n[2],n[3])]+body[i+1:]
        if n[0]=='LOOP':
            yield body[:i]+n[3]+body[i+1:]
            for x in smaller(n[3]): yield body[:i]+[('LOOP',n[1],n[2],x)]+body[i+1:]
            if n[2]!=2: yield body[:i]+[('LOOP',n[1],2,n[3])]+body[i+1:]
        if n[0]=='CS': yield body[:i]+[('T',n[2])]+body[i+1:]; 
        if n[0]=='CS' and n[1]!=('eq',0,1): yield body[:i]+[('CS',('eq',0,1),n[2],n[3])]+body[i+1:]
        if n[0]=='TH': yield body[:i]+[('T',n[1])]+body[i+1:]
if __name__=='__main__':
    r=random.Random('%d/%d'%(seed,index)); g=P.Gen(r); body=g.program(); inline=g.inline
    assert fails([(body,inline)])[0],'does not fail'
    while True:
        c=[(b,inline) for b in smaller(body)]
        if not c: break
        f=fails(c); k=next((i for i,x in enumerate(f) if x),None)
        if k is None: break
        body=c[k][0]; print(len(str(body)),flush=True)
    print(body,'inline',inline); print('\n'.join(lines(body,inline,0)[6:]))
