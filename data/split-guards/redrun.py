"""Shrink a random program while a RUN with every unread pointer null still gives TEXT at run time. usage: redrun.py BINARY ICD SEED INDEX TEXT LIBDIR SELS  (SELS like 2,2,52;0,2,58)"""
import sys,os,random,struct,subprocess
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path.insert(0,S+'/pf')
import ptrfuzz as P, reduce as R
binary,icd,seed,index,text,lib=sys.argv[1:7]; seed=int(seed); index=int(index); sels=[[int(x) for x in s.split(',')]+[0] for s in sys.argv[7].split(';')]
env=dict(R.env,LD_LIBRARY_PATH=lib); every=set(range(8))
def fails(cands):
    codes=P.assemble([(32,R.lines(b,inl,i)) for i,(b,inl) in enumerate(cands)]); tag='%s/pf/rr_%d_%d'%(S,index,os.getpid())
    with open(tag+'.in','wb') as h:
        h.write(struct.pack('<I',len(codes)))
        for c,(b,_) in zip(codes,cands):
            h.write(struct.pack('<I',len(c))); h.write(c.tobytes()); h.write(struct.pack('<I',len(sels)))
            for s in sels: h.write(struct.pack('<5I',*s,sum(1<<k for k in every-P.model(b,s,0)[0])))
    subprocess.run([binary,tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=900); o=open(tag+'.out','rb').read(); at=0; r=[]
    for _ in codes:
        hit=None
        for s in sels:
            if at>=len(o): break
            st,a,b,c,d,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace'); at+=24+n
            if text in log and hit is None: hit=s
        r.append(hit)
    return r
if __name__=='__main__':
    r=random.Random('%d/%d'%(seed,index)); g=P.Gen(r); body=g.program(); inline=g.inline
    h=fails([(body,inline)])[0]; assert h,'does not fail'
    def ok(b):
        try: [P.model(b,s,0) for s in sels]; return True
        except Exception: return False
    while True:
        c=[(b,i) for b in R.smaller(body) if ok(b) for i in ([True,False] if inline else [False])]
        if not c: break
        f=fails(c); k=min((i for i,x in enumerate(f) if x),key=lambda i:(len(str(c[i][0])),c[i][1]),default=None)
        if k is None or (len(str(c[k][0])),c[k][1])>=(len(str(body)),inline): break
        body,inline=c[k]; h=f[k]
    print(body,'inline',inline,'sel',h,'ran',P.model(body,h,0)[0]); print('\n'.join(R.lines(body,inline,0)))
