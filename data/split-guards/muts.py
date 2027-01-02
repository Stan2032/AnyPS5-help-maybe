"""Write mutated copies of the tracker: each breaks one part of the rule."""
S='/tmp/claude-0/s/148478877255/scratchpad/wv/'
s=open(S+'RT.v3.cpp').read()
def mut(name,a,b):
    assert s.count(a)==1,(name,s.count(a)); open(S+'RT.%s.cpp'%name,'w').write(s.replace(a,b))
mut('noref','''            if (m_keptLoads.insert(load).second) {
                ReferenceAfter(*load);
            }
''','')
mut('noslot','''            if (loadedOnEveryPath.contains(load->Argument(1)->Resolve()->ImmediateU32())) {
                continue;
            }
''','')
mut('alldom','''                if (AvailableBefore(*value, position)) {
                    loadedOnEveryPath.insert(value->Argument(1)->Resolve()->ImmediateU32());
                } else {
                    loads.push_back(value);
                }
''','''                loads.push_back(value);
''')
mut('noguard','''            KeepPathLoads(guard.live, inst);
''','')
mut('nomark','''            copy->SetFlags(SrtReadFlags {true});
''','''            static_cast<void>(copy);
''')
mut('stale','''        m_pathLoads.clear();
''','')
