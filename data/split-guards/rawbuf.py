"""Hand-written programs that choose a buffer's V# by path. usage: rawbuf.py BINARY ICD LIBDIR|-
s28..s30 = selectors, pointers: 0xa0 V# A (1.0), 0xa8 V# B (2.0), 0x10 the output V#, 0x60 a T#"""
import sys,struct,subprocess,os
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path.insert(0,S+'/fz')
from gen import assemble
HEAD=['s_load_dwordx4 s[28:31], s[0:1], 0','s_load_dwordx4 s[24:27], s[0:1], 0x10','s_waitcnt 0','v_mov_b32_e32 v6, 0x40400000']
P=lambda k:['s_load_dwordx2 s[2:3], s[0:1], 0x%x'%(0xa0+8*k),'s_waitcnt 0','s_load_dwordx4 s[8:11], s[2:3], 0','s_waitcnt 0']
LOAD=['buffer_load_dword v0, off, s[8:11], 0','s_waitcnt 0']; OUT=['buffer_store_dword v0, off, s[24:27], 0','s_waitcnt 0']
STORE=['buffer_store_dword v6, off, s[8:11], 4','s_waitcnt 0']; RB=['v_mov_b32_e32 v0, 1.0']
on=lambda r,l:['s_cmp_eq_u32 s%d, 0'%r,'s_cbranch_scc1 '+l]
off=['s_mov_b32 exec_lo, 0']; back=['s_mov_b32 exec_lo, -1']; zero=['s_mov_b64 s[8:9], 0','s_mov_b64 s[10:11], 0']
E=['s_endpgm']
CASES={
 'A or B, load':HEAD+on(28,'b')+P(0)+['s_branch c','b:']+P(1)+['c:']+LOAD+OUT+E,
 'B, then A if on':HEAD+P(1)+on(28,'c')+P(0)+['c:']+LOAD+OUT+E,
 'A or lanes off':HEAD+['v_mov_b32_e32 v0, 2.0']+zero+on(28,'b')+P(0)+['s_branch c','b:']+off+['c:']+LOAD+back+OUT+E,
 'A or lanes off, store':HEAD+zero+on(28,'b')+P(0)+['s_branch c','b:']+off+['c:']+STORE+back+RB+OUT+E,
 'A or output, store':HEAD+['s_mov_b64 s[8:9], s[24:25]','s_mov_b64 s[10:11], s[26:27]']+on(28,'c')+P(0)+['c:']+STORE+RB+OUT+E,
 'scalar buffer load':HEAD+on(28,'b')+P(0)+['s_branch c','b:']+P(1)+['c:','s_buffer_load_dword s16, s[8:11], 0','s_waitcnt 0','v_mov_b32_e32 v0, s16']+OUT+E}
RUNS=[('on, all good',(1,0,0,0),0),('on, B null',(1,0,0,0),0x200),('off, all good',(0,0,0,0),0),('off, A null',(0,0,0,0),0x100),('on, A null',(1,0,0,0),0x100)]
if __name__=='__main__':
    binary,icd,lib=sys.argv[1:4]
    env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=icd)
    if lib!='-': env['LD_LIBRARY_PATH']=lib
    pad=['s_mov_b32 s70, 0']*int(os.environ.get('PAD','0'))
    codes=assemble([(32,pad+[x.replace(' b',' b%d'%i) if 'branch' in x and x.endswith(' b') else x.replace(' c','  c%d'%i) if 'branch' in x and x.endswith(' c') else x[:-1]+'%d:'%i if x in('b:','c:') else x for x in v]) for i,v in enumerate(CASES.values())])
    import numpy as np
    for (name,_),c in zip(CASES.items(),codes):
        row=[]
        for rn,sel,nulls in RUNS:
            t='%s/pf/rb_%d'%(S,os.getpid()); w=list(c)
            open(t+'.in','wb').write(struct.pack('<I',1)+struct.pack('<I',len(w))+struct.pack('<%dI'%len(w),*w)+struct.pack('<I',1)+struct.pack('<5I',*sel,nulls))
            p=subprocess.run([binary,t+'.in',t+'.out'],env=env,capture_output=True,timeout=60); o=open(t+'.out','rb').read()
            if len(o)<24: row.append('%s: crashed %s'%(rn,p.stderr.decode(errors='replace')[-200:].replace(chr(10),' '))); continue
            st,a0,a1,_,_,n=struct.unpack_from('<6I',o,0); log=o[24:24+n].decode(errors='replace').strip()
            if os.environ.get('V'): print('   ',name,'|',rn,'|',log[:int(os.environ['V'])].replace(chr(10),' ~ '))
            f=struct.unpack('<f',struct.pack('<I',a0))[0]
            row.append('%s: %s'%(rn,'refused '+log[:150] if st==1 else ('nothing stored' if a0==0xdeadbeef else '%g'%f)+(' +fault' if 'access failed' in log or 'inaccess' in log.lower() else '')))
        print('%-22s'%name,' | '.join(row))
