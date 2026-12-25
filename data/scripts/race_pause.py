# put a 200 ms pause before every top-level check that a storage image is still pending
import re,glob
D='core/libs/prx/libSceAgcDriver/tests/'; P='std::this_thread::sleep_for(std::chrono::milliseconds(200)); '
pat=re.compile(r'^(\s+)((?:Require|require|Check|check)\((?=[^;]*(?:AnyPending(?:Overlaps)?\([^;]*\)|FindPending\([^;]*(?:!= nullptr|== (?:image|live|\w+)\b(?<!nullptr))|HoldPending\())[^;]*;)')
out=[]
for f in sorted(glob.glob(D+'*.cpp')+glob.glob(D+'execution/*.cpp')):
    s=open(f).read(); L=s.split('\n'); n=0
    for i,l in enumerate(L):
        m=pat.match(l)
        if not m or re.search(r'!\s*(?:\w+::)*AnyPending',l) or '== nullptr,' in l and 'FindPending' in l and '!= nullptr' not in l: continue
        prev=L[i-1].strip()
        if re.match(r'(if|for|while|else)\b.*\)?$',prev) and not prev.endswith(('{',';')): continue
        L[i]=m.group(1)+P+l.strip(); n+=1
    if not n: continue
    s='\n'.join(L); k=s.index('#include <')
    for h in ('chrono','thread'):
        if f'#include <{h}>' not in s: s=s[:k]+f'#include <{h}>\n'+s[k:]
    open(f,'w').write(s); out.append((f.replace(D,''),n))
print(len(out),'files',sum(n for _,n in out),'pauses'); print('\n'.join(f'{n} {f}' for f,n in out))
open('/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad/race5/files','w').write('\n'.join(f for f,_ in out))
