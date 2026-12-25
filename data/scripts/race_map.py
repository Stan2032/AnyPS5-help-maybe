import re,json,subprocess,os,collections
S='/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad/race5/'
files=open(S+'files').read().split(); n=open('build-spvt/build.ninja').read()
own=collections.defaultdict(set)
for m in re.finditer(r'CMakeFiles/([\w.-]+)\.dir/tests/((?:execution/)?\w+\.cpp)\.o(?:bj)?:',n): own[m.group(2)].add(m.group(1))
exe=set().union(*(own[f] for f in files)); print('files without a program:',[f for f in files if not own[f]])
j=json.loads(subprocess.run(['ctest','--test-dir','build-spvt','--show-only=json-v1'],capture_output=True,text=True).stdout)
names=[]; paths={}
for t in j['tests']:
    for a in t.get('command',[]):
        if os.path.basename(a) in exe: names.append(t['name']); paths[os.path.basename(a)]=os.path.relpath(a,os.path.abspath('build-spvt')); break
open(S+'names','w').write('\n'.join(names)+'\n'); open(S+'targets','w').write('\n'.join(sorted(paths.values()))+'\n'); print(len(exe),'programs',len(names),'tests; without a test:',sorted(exe-set(paths))[:6])
