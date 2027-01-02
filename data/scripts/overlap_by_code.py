"""overlap.py BRANCH : open PRs whose diff touches the same functions, or that conflict with BRANCH but not with main"""
import json,subprocess,sys,time,re
G=['git','-C','/tmp/claude-0/s/148478877255/scratchpad/hdr']; br=sys.argv[1]; words=sys.argv[2].split('|')
run=lambda *a,**k:subprocess.run([*G,*a],capture_output=True,text=True,**k)
prs={}
for q in ('ResourceTracker','descriptor in:title','"T#" in:title','sampler in:title','"descriptor web"','"register offset"','recompiler in:title','SRT in:title','ReplaceWithArmCopies','WebSelector','"descriptor path"','label:shader shader in:title'):
    for page in (1,2,3):
        r=subprocess.run(['gh','api','-X','GET','search/issues','-f',f'q=repo:boykopovar/AnyPS5 is:pull-request is:open {q}','-f','sort=updated','-f','per_page=100','-f',f'page={page}'],capture_output=True,text=True)
        try: it=json.loads(r.stdout).get('items',[])
        except Exception: print('ERR',q,page,r.stderr[:80]); break
        for i in it: prs[i['number']]=(i['updated_at'][:10],i['user']['login'],i['title'][:100])
        time.sleep(2.2)
        if len(it)<100: break
ns=sorted(prs,reverse=True); print(len(ns),'open PRs')
for k in range(0,len(ns),60):
    f=run('fetch','-q','--no-tags','upstream',*['+refs/pull/%d/head:refs/remotes/upstream-pr/%d'%(n,n) for n in ns[k:k+60]])
    if f.returncode: print('fetch',k,f.stderr[:200])
F='core/shader/recompiler/Optimization/src/ResourceTracker.cpp'; T='core/libs/prx/libSceAgcDriver/tests/execution/GuardedDescriptorSource.cpp'
main=run('rev-parse','upstream/main').stdout.strip(); hit=0
for n in ns:
    h='upstream-pr/%d'%n
    b=run('merge-base',main,h).stdout.strip()
    if not b: print('no base',n); continue
    d=run('diff','-U3',b,h,'--',F,T).stdout
    if not d: continue
    hit+=1; named=[w for w in words if re.search(r'^[+-].*'+re.escape(w),d,re.M)]
    mc=run('merge-tree','--write-tree','--name-only',main,h); bc=run('merge-tree','--write-tree','--name-only',br,h)
    print('#%d %s %s | touches:%s | vs main %s vs ours %s | %s'%(n,prs[n][0],prs[n][1],','.join(named) or '-','ok' if mc.returncode==0 else 'CONFLICT','ok' if bc.returncode==0 else 'CONFLICT',prs[n][2]))
print(hit,'touch the two files')
