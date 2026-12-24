import re,glob,subprocess,os,sys,time,shutil
S='/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad/'; B=S+'asan/build/'; O=S+'asan_out2/'; os.makedirs(O,exist_ok=True)
want=[l.strip() for l in open(sys.argv[1]) if l.strip()]; size=int(sys.argv[2])
txt=''.join(open(f).read() for f in glob.glob(B+'**/CTestTestfile.cmake',recursive=True))
use={}
for m in re.finditer(r'^add_test\((?:\[=\[)?([^\s\]]+)(?:\]=\])?\s+(.*)\)$',txt,re.M):
    for p in re.findall(r'"([^"]+)"',m.group(2)):
        if p.startswith(B+'tests/'): use.setdefault(p[len(B):],[]).append(m.group(1))
done=set(open(O+'done.txt').read().split()) if os.path.exists(O+'done.txt') else set()
todo=[t for t in want if t in use and t not in done]
print(len(want),'programs wanted,',len([t for t in want if t not in use]),'have no test,',len(todo),'to do',flush=True)
env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0',UBSAN_OPTIONS='print_stacktrace=1:halt_on_error=1',APS5_SKIP_TIMING_TESTS='1',GALLIUM_OVERRIDE_CPU_CAPS='avx',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_NO_SHADER_CACHE='1',ANYPS5_REQUIRE_VULKAN='1',VK_ICD_FILENAMES=S+'lvp2608_icd.json')
for i in range(0,len(todo),size):
    b=todo[i:i+size]
    if shutil.disk_usage(S).free<6e9: print('LOW DISK, stopping'); break
    r=subprocess.run(['nice','-n','19','ninja','-C',B,'-j3','-k','0']+b,stdout=open(O+'build.log','a'),stderr=subprocess.STDOUT)
    names=sorted({n for t in b for n in use[t] if os.path.exists(B+t)}); miss=[t for t in b if not os.path.exists(B+t)]
    lf=O+'names.txt'; rx='^('+'|'.join(map(re.escape,names))+')$'
    log=O+'batch%03d.log'%(i//size)
    if names: subprocess.run(['nice','-n','15','ctest','--test-dir',B,'-R',rx,'-j3','--timeout','900','--output-on-failure'],env=env,stdout=open(log,'w'),stderr=subprocess.STDOUT)
    t=open(log,errors='replace').read() if names else ''
    p=len(re.findall(r'Test +#\d+:.* Passed ',t)); k=t.count('***Skipped'); fl=re.findall(r'^\s+\d+ - (\S+) \((?!Skipped)(.*)\)',t,re.M)
    hits=sorted(set(re.findall(r'(?:ERROR: AddressSanitizer: \S+|runtime error: [^\n]{0,120})',t)))
    print(time.strftime('%H:%M',time.gmtime()),'batch',i//size,'tests',len(names),'pass',p,'skip',k,'fail',[(a,c) for a,c in fl],'SAN',hits[:6],('NOT BUILT %s'%miss if miss else ''),flush=True)
    for x in b:
        if os.path.exists(B+x): os.remove(B+x)
    open(O+'done.txt','a').write('\n'.join([x for x in b if x not in miss])+'\n')
print('done',flush=True)
