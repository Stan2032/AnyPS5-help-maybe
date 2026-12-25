# run one ctest entry directly (its own command and environment, no time limit); print seconds and exit code
import json,os,subprocess,sys,time
b,t=sys.argv[1:3]
j=json.loads(subprocess.check_output(['ctest','--test-dir',b,'--show-only=json-v1','-R','^'+t+'$']))
x=j['tests'][0]; env=dict(os.environ); wd=None; lim=None
for p in x['properties']:
    if p['name']=='ENVIRONMENT':
        for e in p['value']: k,v=e.split('=',1); env[k]=v
    if p['name']=='WORKING_DIRECTORY': wd=p['value']
    if p['name']=='TIMEOUT': lim=p['value']
s=time.time(); r=subprocess.run(x['command'],env=env,cwd=wd,stdout=open(sys.argv[3],'w'),stderr=subprocess.STDOUT)
print(f"{time.time()-s:.1f}s rc={r.returncode} limit={lim}")
