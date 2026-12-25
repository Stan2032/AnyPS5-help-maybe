# keep both branches' add_test lines and take the union of the snapshotImageTableTests list (order: ours, then theirs' extras)
import re
F='core/libs/prx/libSceAgcDriver/tests/cmake/agc_driver_image_table_tests.cmake'; s=open(F).read()
m=re.search(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',s,re.S); assert s.count('<<<<<<< ')==1
a,b=m.group(1).splitlines(),m.group(2).splitlines()
adds=[l for l in a+b if 'add_test(' in l]; sa,sb=[[l for l in x if l.strip().startswith('set(snapshotImageTableTests')] for x in (a,b)]
assert len(sa)==len(sb)==1 and len(adds)+1==len(set(a+b))-1
ta,tb=sa[0].rstrip().rstrip(')').split(),sb[0].rstrip().rstrip(')').split(); u=ta+[t for t in tb if t not in ta]
open(F,'w').write(s[:m.start()]+'\n'.join(adds)+'\n    '+' '.join(u)+')\n'+s[m.end():]); print(len(ta)-1,len(tb)-1,len(u)-1)
