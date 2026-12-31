import os,sys,subprocess,unittest
temp,version,out=sys.argv[1:4]
os.environ["TEMP"]=os.environ["TMP"]=temp; os.environ["PATH"]=r"Z:\tmp\claude-0\s\148478877255\scratchpad\win\git\Library\cmd"+";"+os.environ.get("PATH","")
sys.path[:0]=[rf"C:\{version}\tools",rf"C:\{version}\tools\tests"]
import performance_pair, test_performance_pair as t
real=performance_pair.git; skipped=[]
def git(repo,*a):
    if a[0]=="submodule": skipped.append(a); return ""
    return real(repo,*a)
performance_pair.git=git
with open(rf"C:\{out}.txt","w") as f:
    f.write(f"{sys.version.split()[0]} {os.name} {subprocess.run(['git','--version'],capture_output=True,text=True).stdout.strip()}\n"); f.flush()
    r=unittest.TextTestRunner(stream=f,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(t))
    f.write(f"submodule commands skipped: {len(skipped)}\nALLDONE\n")
