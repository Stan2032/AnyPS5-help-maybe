import os,subprocess,time
os.environ["PATH"]=r"Z:\tmp\claude-0\s\148478877255\scratchpad\win\git\Library\cmd"+";"+os.environ.get("PATH","")
os.makedirs(r"C:\probe",exist_ok=True)
def go(*a):
    t=time.time()
    try: r=subprocess.run(a,cwd=r"C:\probe",capture_output=True,text=True,timeout=20,stdin=subprocess.DEVNULL); print(a[1:],"exit",r.returncode,round(time.time()-t,1),"s",(r.stdout+r.stderr)[-90:].strip(),flush=True)
    except subprocess.TimeoutExpired: print(a[1:],"HANGS (20 s)",flush=True)
go("git","init","-q"); go("git","status","--short"); go(r"Z:\tmp\claude-0\s\148478877255\scratchpad\win\git\Library\usr\bin\sh.exe","-c","echo shell"); go(r"Z:\tmp\claude-0\s\148478877255\scratchpad\win\git\Library\usr\bin\sh.exe","-c","echo a | cat"); go("git","submodule","status")
print("done",flush=True)
