# adds two switchable faults to the bindless path, for the local control build only
p='core/libs/prx/libSceAgcDriver/Graphics/src/BindlessTable.cpp'; s=open(p).read()
a='''    std::lock_guard lock(mutex);
    return keys.Insert(key, value);'''
b='''    std::lock_guard lock(mutex);
    static const char* const sabotage = std::getenv("SABOTAGE_BINDLESS");
    auto stored = value;
    if (sabotage != nullptr && sabotage[0] == 's') stored.slot = 0u;
    if (sabotage != nullptr && sabotage[0] == 'm') stored.mode = 0u;
    return keys.Insert(key, stored);'''
assert s.count(a)==1; s=s.replace(a,b)
if '#include <cstdlib>' not in s:
    i=s.index('#include <'); s=s[:i]+'#include <cstdlib>\n'+s[i:]
open(p,'w').write(s)
