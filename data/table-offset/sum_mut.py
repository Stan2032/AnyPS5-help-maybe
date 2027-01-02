import subprocess,os,glob
S='/tmp/claude-0/s/148478877255/scratchpad/'; W=S+'wbase/'; p=W+'core/shader/recompiler/Optimization/src/ResourceTracker.cpp'; src=open(p).read()
base=subprocess.run(['git','-C',W,'show','e21252e161d:core/shader/recompiler/Optimization/src/ResourceTracker.cpp'],capture_output=True,text=True).stdout
M=[('carry taken as the sum','if (!immediateU32(value->Argument(1), component) || component != 0u) {','if (!immediateU32(value->Argument(1), component)) {'),
('loose comparison of the two terms','EquivalentValue(m_program.Resources(), left, right, RuntimeReadComparison::SameInstruction) && sum','EquivalentValue(m_program.Resources(), left, right) && sum'),
('negative constant kept','|| (!address && addend >= 0x80000000u)',''),
('negative constant also for pointers','(!address && addend >= 0x80000000u)','(addend >= 0x80000000u)'),
('constant counted twice','                addend = 0;\n',''),
('constant counted twice on a path','                    armAddend = 0;\n',''),
('run-time tables too','(dynamic && (address || offset->Opcode() != IrOpcode::ReadFirstLane)) || ',''),
('known offset as a key','if (value->HasImmediate() || value->Type() != IrType::U32) {','if (value->Type() != IrType::U32) {'),
('first-lane rule of main',None,None)]
env=dict(os.environ,GALLIUM_OVERRIDE_CPU_CAPS='avx',LP_NATIVE_VECTOR_WIDTH='256',MESA_SHADER_CACHE_DISABLE='true',ANYPS5_REQUIRE_VULKAN='1',ANYPS5_NO_SHADER_CACHE='1',XDG_RUNTIME_DIR=S+'flip/xdg',VK_ICD_FILENAMES=S+'mesa/lvp26.2.6.json')
T=['agc_driver_table_offsets_tests','agc_driver_image_table_tests','agc_driver_bindless_table_tests','agc_driver_read_first_lane_tests','agc_driver_image_table_variants_tests']
def build(): return subprocess.run(['nice','-n','8','ninja','-C',W+'build','-j1','core/libs/libs/unpatched/libSceAgcDriver.prx','agc_shader_memory_tests'],capture_output=True,text=True)
def go(name):
    b=build()
    if b.returncode: print('%-38s DOES NOT BUILD %s'%(name,b.stdout[-300:]),flush=True); return
    out=[]
    for t in T:
        try: q=subprocess.run([W+'build/tests/'+t],env=env,capture_output=True,text=True,timeout=400); out.append('%s %s'%(t[11:-6],{0:'pass',77:'skip'}.get(q.returncode,'FAIL: '+(q.stderr+q.stdout).strip().split('\n')[-1][:170])))
        except subprocess.TimeoutExpired: out.append(t[11:-6]+' TIMEOUT')
    x=[f for f in glob.glob(W+'build/**/agc_shader_memory_tests',recursive=True) if os.path.isfile(f)][0]
    q=subprocess.run(['setarch','-R',x],env=env,capture_output=True,text=True,timeout=900); out.append('plan '+('pass' if q.returncode==0 else 'FAIL: '+(q.stderr+q.stdout).strip().split('\n')[-1][:170]))
    print('%-38s %s'%(name,' | '.join(out)),flush=True)
try:
    go('no change')
    for name,a,b in M:
        if a is None: open(p,'w').write(base)
        else:
            assert src.count(a)==1,(name,src.count(a)); open(p,'w').write(src.replace(a,b))
        go(name)
finally:
    open(p,'w').write(src); print('restored',build().returncode)
