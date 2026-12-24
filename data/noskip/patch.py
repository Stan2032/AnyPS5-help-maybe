# temporary probe, never commit: PROBE_NOSKIP=1 turns the llvmpipe-only skips off
import re,os
B='/home/user/proto-denorm/core/libs/prx/libSceAgcDriver/tests/'
n=0
for f in ['Mesh.cpp']+['execution/%s.cpp'%x for x in 'MeshWaves MeshDrawRelocation MeshIndexCache MeshProvokingVertex MeshProvokingLayer MeshVectorWindowWaves MeshBarycentricEmulation ImageTable ViewportIndex'.split()]:
    s=open(B+f).read(); s2,k=re.subn(r'(device(?:->|\.)DeviceName\(\)\.starts_with\("llvmpipe"\))',r'(\1 && std::getenv("PROBE_NOSKIP") == nullptr)',s); assert k,f
    if '#include <cstdlib>' not in s2: s2=s2.replace('#include <','#include <cstdlib>\n#include <',1)
    open(B+f,'w').write(s2); n+=k
f='execution/VulkanTestDevice.hpp'; s=open(B+f).read(); o='    if (device.DriverId() != VK_DRIVER_ID_MESA_LLVMPIPE) return false;\n'; assert s.count(o)==1
s=s.replace(o,o+'    if (std::getenv("PROBE_NOSKIP") != nullptr) return false;\n')
if '#include <cstdlib>' not in s: s=s.replace('#include <','#include <cstdlib>\n#include <',1)
open(B+f,'w').write(s)
f='execution/FlatApertures.cpp'; s=open(B+f).read(); o='device.DriverId() != VK_DRIVER_ID_MESA_LLVMPIPE) return false;'; assert s.count(o)==1
s=s.replace(o,'device.DriverId() != VK_DRIVER_ID_MESA_LLVMPIPE || std::getenv("PROBE_NOSKIP") != nullptr) return false;')
if '#include <cstdlib>' not in s: s=s.replace('#include <','#include <cstdlib>\n#include <',1)
open(B+f,'w').write(s); print('patched',n+2)
