import re,glob,subprocess,os,time,shutil
S='/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad/'; B=S+'asan/build/'; O=S+'asan_out/'
txt=''.join(open(f).read() for f in glob.glob(B+'**/CTestTestfile.cmake',recursive=True))
cmd={}; prop={}
for m in re.finditer(r'^add_test\((?:\[=\[)?([^\s\]]+)(?:\]=\])?\s+(.*)\)$',txt,re.M): cmd[m.group(1)]=re.findall(r'"((?:[^"\\]|\\.)*)"',m.group(2))
for m in re.finditer(r'^set_tests_properties\((?:\[=\[)?([^\s\]]+)(?:\]=\])?\s+PROPERTIES\s+(.*)\)$',txt,re.M): prop[m.group(1)]=m.group(2)
out=sorted({n for f in glob.glob(O+'batch*.log') for n in re.findall(r'^\s+\d+ - (\S+) \(Timeout\)',open(f,errors='replace').read(),re.M)})
print(len(out),'timed-out tests',flush=True)
base=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='print_stacktrace=1:halt_on_error=1',GALLIUM_OVERRIDE_CPU_CAPS='avx',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_NO_SHADER_CACHE='1',ANYPS5_REQUIRE_VULKAN='1',APS5_SKIP_TIMING_TESTS='1',VK_ICD_FILENAMES=S+'lvp2608_icd.json')
by={}
for n in out: by.setdefault(cmd[n][0],[]).append(n)
for exe,names in by.items():
    if shutil.disk_usage(S).free<5e9: print('LOW DISK'); break
    subprocess.run(['ninja','-C',B,'-j4',exe[len(B):]],stdout=open(O+'build.log','a'),stderr=subprocess.STDOUT)
    if not os.path.exists(exe): print('NOT BUILT',exe,flush=True); continue
    for n in names:
        p=prop.get(n,''); env=dict(base)
        e=re.search(r'(?:^|\s)ENVIRONMENT "((?:[^"\\]|\\.)*)"',p)
        for kv in (e.group(1).split(';') if e else []):
            if '=' in kv: k,v=kv.split('=',1); env[k]=v
        w=re.search(r'WORKING_DIRECTORY "([^"]*)"',p); t=time.time(); log=O+'long_'+n+'.log'
        try: rc=subprocess.run(cmd[n],env=env,cwd=w.group(1) if w else B,stdout=open(log,'w'),stderr=subprocess.STDOUT,timeout=1500).returncode
        except subprocess.TimeoutExpired: rc='TIMEOUT 1500'
        s=open(log,errors='replace').read(); h=sorted(set(re.findall(r'(?:ERROR: AddressSanitizer: \S+|runtime error: [^\n]{0,160})',s)))
        print(time.strftime('%H:%M',time.gmtime()),n,'rc',rc,'%ds'%(time.time()-t),'SAN',h[:5],flush=True)
    os.remove(exe)
print('done',flush=True)
