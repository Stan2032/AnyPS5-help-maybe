import re,glob,subprocess,os,time,sys
S='/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad/'; A=S+'asan/'; B=A+'build/'; O=S+'asan_out2/'
D=A+'core/libs/prx/libSceAgcDriver/tests/execution/'
old='((flushed ? row.inputsFlushed : row.inputsPreserved)[pair / 32u] >> (pair % 32u)) & 1u;'
new='((flushed ? row.inputsFlushed[pair / 32u] : row.inputsPreserved[pair / 32u]) >> (pair % 32u)) & 1u;'
for f in ('VCmpF16DenormalModes.cpp','VCmpF32DenormalModes.cpp'):
    s=open(D+f).read(); assert s.count(old)==1; open(D+f,'w').write(s.replace(old,new))
T=['agc_driver_'+x+'_tests' for x in 'vcmp_f16_denormal_modes vcmp_f32_denormal_modes dumped_constant_capture pipelined_flush_read_order alpha_to_coverage precheck_memo stencil_replay'.split()]
r=subprocess.run(['ninja','-C',B,'-j4']+['tests/'+t for t in T],stdout=open(O+'r2b_build.log','w'),stderr=subprocess.STDOUT)
print(time.strftime('%H:%M',time.gmtime()),'build rc',r.returncode,flush=True)
if r.returncode: sys.exit(1)
txt=''.join(open(f).read() for f in glob.glob(B+'**/CTestTestfile.cmake',recursive=True))
cmd={}; prop={}
for m in re.finditer(r'^add_test\((?:\[=\[)?([^\s\]]+)(?:\]=\])?\s+(.*)\)$',txt,re.M): cmd[m.group(1)]=re.findall(r'"((?:[^"\\]|\\.)*)"',m.group(2))
for m in re.finditer(r'^set_tests_properties\((?:\[=\[)?([^\s\]]+)(?:\]=\])?\s+PROPERTIES\s+(.*)\)$',txt,re.M): prop[m.group(1)]=m.group(2)
base=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='print_stacktrace=1:halt_on_error=1',GALLIUM_OVERRIDE_CPU_CAPS='avx',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_NO_SHADER_CACHE='1',ANYPS5_REQUIRE_VULKAN='1',APS5_SKIP_TIMING_TESTS='1',VK_ICD_FILENAMES=S+'lvp2608_icd.json')
def run(n,extra={},tag=''):
    n='agc_driver_'+n; p=prop.get(n,''); env=dict(base)
    for kv in re.search(r'(?:^|\s)ENVIRONMENT "((?:[^"\\]|\\.)*)"',p).group(1).split(';'):
        k,v=kv.split('=',1); env[k]=v
    env.update(extra); w=re.search(r'WORKING_DIRECTORY "([^"]*)"',p); t=time.time(); log=O+'r2b_'+n+tag+'.log'
    try: rc=subprocess.run(cmd[n],env=env,cwd=w.group(1) if w else B,stdout=open(log,'w'),stderr=subprocess.STDOUT,timeout=1500).returncode
    except subprocess.TimeoutExpired: rc='TIMEOUT'
    s=open(log,errors='replace').read(); return rc,time.time()-t,sorted(set(re.findall(r'(?:ERROR: AddressSanitizer: \S+|runtime error: [^\n]{0,160})',s)))
for n in 'vcmp_f16_denormal_modes vcmp_f32_denormal_modes alpha_to_coverage_sample_mask_export precheck_memo precheck_memo_off stencil_replay_no_gpl stencil_replay_unsuppressed'.split():
    rc,s,h=run(n); print(time.strftime('%H:%M',time.gmtime()),n,'rc',rc,'%ds'%s,'SAN',h[:3],flush=True)
for n in 'dumped_constant_capture pipelined_flush_read_order pipelined_flush_read_order_draw_pipeline pipelined_flush_read_order_plan_verify'.split():
    for tag,ex in (('_idleon',{}),('_idleoff',{'APS5_NO_IDLE_STORE':'1'})):
        rs=[run(n,ex,tag+str(i)) for i in range(10)]
        print(time.strftime('%H:%M',time.gmtime()),n,tag,'rc',[x[0] for x in rs],'SAN',sorted({y for x in rs for y in x[2]})[:3],flush=True)
subprocess.run(['git','-C',A,'checkout','-q','--','core']); print('done',flush=True)
