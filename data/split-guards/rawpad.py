"""Hand-written programs in the pointer harness. usage: raw.py BINARY ICD LIBDIR
s28..s31 = selectors, s[0:1]+0x60+8k = pointer k (0-4 a T#, 5-7 an S#), 0x40 a direct T#"""
import sys,struct,subprocess,os
S='/tmp/claude-0/s/148478877255/scratchpad'; sys.path.insert(0,S+'/pf')
import ptrfuzz as P
LOAD=['s_load_dwordx2 s[2:3], s[0:1], 0x60','s_waitcnt 0','s_load_dwordx8 s[8:15], s[2:3], 0','s_waitcnt 0']
USE=['image_sample_lz v[0:3], v[10:11], s[8:15], s[20:23] dmask:0xf dim:SQ_RSRC_IMG_2D','s_waitcnt 0','buffer_store_dword v0, off, s[24:27], 0','s_waitcnt 0']
SAMP=['s_load_dwordx2 s[2:3], s[0:1], 0x90','s_waitcnt 0','s_load_dwordx4 s[20:23], s[2:3], 0','s_waitcnt 0']
on=lambda l:['s_cmp_eq_u32 s28, 0','s_cbranch_scc1 '+l]
vcc=lambda l:['v_mov_b32_e32 v20, s28','v_cmp_ne_u32_e32 vcc_lo, 0, v20','s_cbranch_vccz '+l]
save=lambda l:['v_mov_b32_e32 v20, s28','v_cmp_ne_u32_e32 vcc_lo, 0, v20','s_and_saveexec_b32 s40, vcc_lo','s_cbranch_execz '+l]
H=P.HEAD; NS=[x for x in H if 's[20:23]' not in x]
DT=['s_load_dwordx8 s[8:15], s[0:1], 0x40','s_waitcnt 0']
USE2=[x.replace('s[24:27], 0','s[24:27], 4') for x in USE]
exitv=lambda l:['v_mov_b32_e32 v20, s29','v_cmp_eq_u32_e32 vcc_lo, 2, v20','s_cbranch_vccnz '+l]
exits=lambda l:['s_cmp_eq_u32 s29, 2','s_cbranch_scc1 '+l]
two=lambda l:['s_cmp_eq_u32 s30, 0','s_cbranch_scc1 '+l]
E=['d:','s_endpgm']
TP=lambda k:['s_load_dwordx2 s[2:3], s[0:1], 0x%x'%(0x60+8*k),'s_waitcnt 0','s_load_dwordx8 s[8:15], s[2:3], 0','s_waitcnt 0']
skipexit=lambda ex:['s_cmp_eq_u32 s30, 0','s_cbranch_scc0 b']+ex('d')+['b:']
armexit=lambda ex,arm:['s_cmp_eq_u32 s30, 0','s_cbranch_scc1 b']+arm+['s_branch c','b:']+ex('d')+['c:']
CASES={'1 S by pointer, T after exit by pointer':H+DT+on('a')+SAMP+skipexit(exitv)+TP(0)+['a:']+USE+E,
 '2 same, scalar exit':H+DT+on('a')+SAMP+skipexit(exits)+TP(0)+['a:']+USE+E,
 '3 T then S, one exit':H+DT+on('a')+SAMP+exitv('d')+TP(0)+['a:']+USE+E,
 '4 arm T1, exit, T0':H+DT+on('a')+SAMP+armexit(exitv,TP(1))+TP(0)+['a:']+USE+E,
 '5 arm T1, exit':H+DT+on('a')+SAMP+armexit(exitv,TP(1))+['a:']+USE+E,
 '6 arm T1, exit, T0, default S by pointer':NS+['s_load_dwordx2 s[2:3], s[0:1], 0x98','s_waitcnt 0','s_load_dwordx4 s[20:23], s[2:3], 0','s_waitcnt 0']+DT+on('a')+SAMP+armexit(exitv,TP(1))+TP(0)+['a:']+USE+E,
 '7 as 6, other arm loads T0':NS+['s_load_dwordx2 s[2:3], s[0:1], 0x98','s_waitcnt 0','s_load_dwordx4 s[20:23], s[2:3], 0','s_waitcnt 0']+DT+on('a')+SAMP+skipexit(exitv)+TP(0)+['s_branch e','a:']+TP(0)+['e:']+USE+E,
 '8 as 1, other arm loads T0':H+DT+on('a')+SAMP+skipexit(exitv)+TP(0)+['s_branch e','a:']+TP(0)+['e:']+USE+E}
import captest as C
MAP={'sample':'a','other':'b','both':'c','done':'d'}
fit=lambda L:[(MAP[x[:-1]]+':') if x.endswith(':') else ' '.join(x.split()[:-1]+[MAP[x.split()[-1]]]) if 'branch' in x else x for x in L]
CASES['9 test program']=fit(C.prog(T=0x40,V=0x10,M=0,P0=0x60,P1=0x68,PF=0x90,PD=0x98))
CASES['0 S by pointer, no exit']=H+DT+on('a')+SAMP+TP(0)+['a:']+USE+E
PAD=['v_add_f32_e32 v%d, 1.0, v%d'%(30+i%8,30+i%8) for i in range(int(os.environ.get('PAD','0')))]
CASES={k:PAD+v for k,v in CASES.items()}
RUNS=[('on',(1,0,0,0),0),('off',(0,0,0,0),0),('off, all feature null',(0,0,0,0),0x43),('on, sampler null',(1,0,0,0),0x40)]
if __name__=='__main__':
    binary,icd,lib=sys.argv[1:4]; env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',APS5_NO_PIPELINE_JOURNAL='1',XDG_RUNTIME_DIR=S+'/flip/xdg',VK_ICD_FILENAMES=icd)
    if lib!='-': env['LD_LIBRARY_PATH']=lib
    L=[[(x[0]+'end%d:'%i) if x in('a:','b:','c:','d:','e:') else (x[:-1]+x[-1]+'end%d'%i) if x.startswith(('s_cbranch','s_branch')) else x for x in c] for i,c in enumerate(CASES.values())]
    tag='%s/pf/raw_%d'%(S,os.getpid())
    for (name,_),c in zip(CASES.items(),P.assemble([(32,l) for l in L])):
        for run,sel,nulls in RUNS:
            with open(tag+'.in','wb') as h: h.write(struct.pack('<2I',1,len(c))+c.tobytes()+struct.pack('<6I',1,*sel,nulls))
            subprocess.run([binary,tag+'.in',tag+'.out'],env=env,capture_output=True,timeout=100); o=open(tag+'.out','rb').read()
            st,a,*_,n=struct.unpack_from('<6I',o,0); log=o[24:24+n].decode(errors='replace')
            f=struct.unpack('<f',struct.pack('<I',a))[0]; line=next((x for x in log.split('\n') if 'inaccessible' in x or 'failed' in x),log.split('\n')[0])
            print('%-42s %-22s %s'%(name,run,'REFUSED '+line[:30] if st==1 else ('STOPPED '+line[line.find('address'):][:60] if 'access failed' in log else ('nothing stored' if a==0xdeadbeef else 'stored %.3f'%f))))
    os.unlink(tag+'.in'); os.unlink(tag+'.out')
