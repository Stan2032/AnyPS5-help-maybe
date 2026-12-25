p='core/libs/prx/libSceAgcDriver/tools/ShaderReplay.cpp'; s=open(p).read()
old='    if (g_bindless) request.request.target.bindlessImages = true;\n'
assert s.count(old)==1
s=s.replace(old,old+'    request.request.target.bdaAbiVersion = ShaderRecompiler::BdaAbi::Version;\n',1)
if '#include "BdaAbi.hpp"' not in s: s='#include "BdaAbi.hpp"\n'+s
open(p,'w').write(s)
