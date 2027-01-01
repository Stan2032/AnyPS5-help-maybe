# the unit test against deliberately broken implementations
import subprocess,sys,re
S='/tmp/claude-0/s/148478877255/scratchpad/'; src=open(S+'w28866/core/shader/recompiler/Optimization/src/LaneImplication.cpp').read()
t=open(S+'wl/v3/mutate.py').read(); i=t.index('M={'); j=t.index('\n}\n',i)+3; ns={}; exec(t[i:j],ns); M=ns['M']
M['reads_by_operands']=("RuntimeReadComparison::SameInstruction","RuntimeReadComparison::ByOperands")
M['never_gives_up']=("gaveUp = gaveUp || ++steps > StepLimit;","++steps;")
M['any_height']=("gaveUp = gaveUp || height > HeightLimit;","")
M['answer_after_limit']=("        if (masks.GaveUp()) return false;\n","")
a,b=M['substitute_twice']; M['substitute_twice']=(a,b.replace('depth < 8u','nest < 8').replace('{ Mask again','{ static int nest = 0; Mask again').replace('fresh; again = ','fresh; ++nest; again = ').replace(', depth + 1u','').replace('rewritten, depth','rewritten')); M['substitute_twice']=(a,re.sub(r'(again = before\([^;]*;)',r'\1 --nest;',M['substitute_twice'][1]))
only=sys.argv[1:]
for name,(a,b) in M.items():
    if only and name not in only: continue
    if src.count(a)!=1: print(f'{name:20} PATTERN {src.count(a)}'); continue
    f=S+f'wl/v3/u/mut_{name}.cpp'; open(f,'w').write(src.replace(a,b)); o=S+f'wl/v3/u/mut_{name}'
    q=subprocess.run(['bash',S+'wl/v3/ubuild.sh',f,o],capture_output=True,text=True)
    if 'error:' in q.stderr: print(f'{name:20} DOES NOT COMPILE',q.stderr[q.stderr.index('error:'):][:200]); continue
    try: q=subprocess.run([o],capture_output=True,text=True,timeout=120); print(f'{name:20} {"caught" if q.returncode==1 else "NOT CAUGHT" if q.returncode==0 else q.returncode} | {q.stderr.splitlines()[0][:110] if q.stderr else q.stdout.strip()}',flush=True)
    except subprocess.TimeoutExpired: print(f'{name:20} TIMEOUT')
