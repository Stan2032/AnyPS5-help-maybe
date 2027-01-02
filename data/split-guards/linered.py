"""shrink a refused program line by line. usage: linered.py (env B I L = binary, icd, libdir)"""
import sys,os,struct,subprocess
S='/tmp/claude-0/s/148478877255/scratchpad'
B,I,LD=os.environ['B'],os.environ['I'],os.environ['L']
sys.argv=['x',B,I,'2','330','x',LD,'0,0,0']; sys.path.insert(0,S+'/pf')
import ptrfuzz as P, redrun as Q
def refused(progs,sel=(0,0,0,0),null=int(os.environ['NULL'],16)):
    def own(p,k):
        labs=[t[:-1] for t in p if t.endswith(':')]
        return [(t[:-1]+'_q%d:'%k) if t.endswith(':') else (t+'_q%d'%k) if 'branch' in t else t for t in p]
    codes=P.assemble([(32,own(p,k)) for k,p in enumerate(progs)]); tag='%s/pf/lr_%d'%(S,os.getpid())
    with open(tag+'.in','wb') as h:
        h.write(struct.pack('<I',len(codes)))
        for c in codes: h.write(struct.pack('<I',len(c))+c.tobytes()+struct.pack('<I',1)+struct.pack('<5I',*sel,null))
    subprocess.run([B,tag+'.in',tag+'.out'],env=Q.env,capture_output=True,timeout=300); o=open(tag+'.out','rb').read(); at=0; r=[]
    for _ in progs:
        if at+24>len(o): r.append(False); continue
        st,*w,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace'); at+=24+n; r.append(st==1 and 'no flat SRT' in log)
    return r
body=eval(sys.stdin.read())
L=Q.R.lines(body,True,0); print('start',len(L),refused([L])[0])
size=4
while size:
    i=0; changed=False
    cands=[L[:k]+L[k+size:] for k in range(0,len(L)-size+1)]
    ok=[]
    for s in range(0,len(cands),24):
        part=cands[s:s+24]
        for k,x in enumerate(part):
            labs=[t[:-1] for t in x if t.endswith(':')]; need=[t.split()[-1] for t in x if 'branch' in t]
            if any(n not in labs for n in need): part[k]=L
        for k,(x,f) in enumerate(zip(part,refused(part))):
            if f and x is not L: ok.append(s+k)
        if ok: break
    if ok: L=cands[ok[0]]
    else: size//=2
print(len(L)); print('\n'.join(L))
