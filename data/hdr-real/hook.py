import re
S='/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad'
p='core/libs/prx/libSceAgcDriver/tools/ShaderReplay.cpp'; s=open(p).read()
d=open(S+'/swz/replay_freeze_hook.diff').read()
hook='\n'.join(l[1:] for l in d.split('\n') if l.startswith('+') and not l.startswith('+++') and '#include' not in l)+'\n'
hook=hook.replace('GetPreparedArtifact(*handle).spirv;','GetPreparedArtifact(*handle).spirv.Words();')
anchor='            return OutputSpirv(path, ShaderRecompiler::GetPreparedArtifact(*handle).spirv.Words());\n'
assert s.count(anchor)==1
s=s.replace(anchor,hook+anchor,1)
s='#include "SpirvBackend/SpirvSpecialization.hpp"\n#include <cstdlib>\n#include <set>\n'+s
open(p,'w').write(s)
