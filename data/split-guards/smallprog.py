"""All small programs of one family; which does a build refuse when every pointer on a path not taken is null? usage: enum.py BINARY ICD LIBDIR"""
import sys,struct,subprocess,os,itertools
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path.insert(0,S+'/pf')
import ptrfuzz as P, redrun as Q
A,B,C=('eq',0,1),('eq',1,1),('bit',2,0); V=('vcc',1,1)
inner=[[],[('EXIT',B)],[('EXIT',V)],[('IF',B,[('EXIT',C)],[])],[('IF',B,[('EXIT',V)],[])],[('T',0)],[('IF',B,[('T',0)],[])],[('IF',B,[('EXIT',C),('T',0)],[])],[('X',0)],[('EXIT',B),('X',0)],[('IF',B,[('EXIT',C)],[]),('X',0)],[('IF',B,[('S',7)],[])],[('IF',B,[('EXIT',C),('S',7)],[])]]
other=[[],[('T',0)],[('X',1)],[('D',)],[('S',7)],[('X',1),('T',0)]]
first=[[('D',)],[('D',),('S',7)],[('T',4)]]
cands=[f+[('IF',A,[l]+i,o),('X',2)] for f in first for l in (('S',6),('T',1)) for i in inner for o in other]
cands.sort(key=lambda b:len(str(b)))
SEL=[(0,0,0,0),(0,1,1,0)] if 'QUICK' in os.environ else [(0,0,0,0),(0,1,0,0),(0,0,1,0),(0,1,1,0),(1,0,0,0),(1,1,0,0),(1,0,1,0),(1,1,1,0)]
if 'SHARD' in os.environ: cands=cands[int(os.environ['SHARD'])::3]
if 'ONLY' in os.environ: cands=[eval(l.split(' ',1)[1]) for l in open(os.environ['ONLY']) if l[:1] in 'R.sWr' and '[' in l]
def M(b,s):
    try: return P.model(b,s,0)
    except TypeError: return None
if __name__=='__main__':
    Q.sels=SEL; tag='%s/pf/en_%d'%(S,os.getpid()); hits=[]
    cnt={}
    for k in range(0,len(cands),20):
        part=cands[k:k+20]; codes=P.assemble([(32,Q.R.lines(b,True,i)) for i,b in enumerate(part)])
        with open(tag+'.in','wb') as h:
            h.write(struct.pack('<I',len(codes)))
            for c,b in zip(codes,part):
                h.write(struct.pack('<I',len(c))+c.tobytes()+struct.pack('<I',len(SEL)))
                for s in SEL: m=M(b,s); h.write(struct.pack('<5I',*s,sum(1<<j for j in set(range(8))-m[0]) if m else 0))
        subprocess.run([Q.binary,tag+'.in',tag+'.out'],env=Q.env,capture_output=True,timeout=300); o=open(tag+'.out','rb').read(); at=0
        for b in part:
            res=[]
            for s in SEL:
                if at>=len(o): res.append('?'); continue
                st,*w,n=struct.unpack_from('<6I',o,at); log=o[at+24:at+24+n].decode(errors='replace'); at+=24+n; m=M(b,s)
                if not m: res.append('-'); continue
                out=m[2]
                f=[struct.unpack('<f',struct.pack('<I',x))[0] for x in w]; good=all((x==0xdeadbeef) if j not in out else abs(y-out[j])<1e-3 for j,(x,y) in enumerate(zip(w,f)))
                res.append('R' if st==1 and 'no flat SRT' in log else 'r' if st==1 else '.' if good else 's' if all(x==0xdeadbeef for x in w) else 'W')
            for x in res: cnt[x]=cnt.get(x,0)+1
            if 'R' in res or '-v' in sys.argv: (hits.append((''.join(res),b)), print(''.join(res),b,flush=True))
    print('programs',len(cands),'runs: .=right s=stopped R=refused r=refused otherwise W=wrong',cnt)
    
