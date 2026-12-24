# usage: agc_targets.py <build dir> <name regex>: every ninja target named anywhere in the matching tests' commands
# (not only the first word: many tests start through "cmake -E env" or a python helper)
import re,glob,sys,os,subprocess
B=os.path.abspath(sys.argv[1]); rx=re.compile(sys.argv[2]); t=set(); n=0; none=[]
have={l.split(':')[0] for l in subprocess.run(['ninja','-C',B,'-t','targets','all'],capture_output=True,text=True).stdout.splitlines()}
for f in glob.glob(B+'/**/CTestTestfile.cmake',recursive=True):
    for name,rest in re.findall(r'add_test\(\[=*\[([^\]]+)\]=*\] (.*)\)$',open(f).read(),re.M):
        if not rx.search(name): continue
        n+=1; found={p[len(B)+1:] for q in re.findall(r'"([^"]*)"',rest) for p in re.findall(re.escape(B)+r'/[^\s;=]+',q)}
        ok={p for p in found if p in have}; t|=ok
        if not ok: none.append(name)
print(' '.join(sorted(t))); print(f'tests {n}, targets {len(t)}, tests without a build target {len(none)}: {" ".join(none[:12])}',file=sys.stderr)
