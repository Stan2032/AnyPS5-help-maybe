# variant.py noprobe|oldmark : edit the #32535 tree
import re,subprocess,sys
R='core/shader/recompiler/SpirvBackend/src/'; v=sys.argv[1]
if v=='noprobe':
    p=R+'SpirvBdaRead.cpp'; s=open(p).read(); i=s.index('void DefineBdaByteWriteFunctions('); j=s.index('\nvoid ',i+10); b=s[i:j]
    assert b.count('if (state.bdaWriteProbeFunction != 0) {')==2
    open(p,'w').write(s[:i]+b.replace('if (state.bdaWriteProbeFunction != 0) {','if (false) {')+s[j:])
if v=='oldmark':
    p=R+'SpirvBdaLookup.cpp'; s=open(p).read(); m=subprocess.check_output(['git','show','cf49d759856:'+p]).decode()
    def body(t): i=t.index('void EmitBdaMarkWritten('); return i,t.index('\n}\n',i)+3
    a,b=body(s); c,d=body(m); open(p,'w').write(s[:a]+m[c:d]+s[b:])
