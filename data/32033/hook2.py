# measurement only, never committed: print the size after constants are filled in. REPLAY_FREEZE=default, or REPLAY_FREEZE=snap to turn #32033's point-sample path on for every sampler
S='/tmp/claude-0/-home-user/85889a9d-9064-5b75-bd99-586aa48a3cfc/scratchpad'
p='core/libs/prx/libSceAgcDriver/tools/ShaderReplay.cpp'; s=open(p).read()
new='            return OutputSpirv(path, ShaderRecompiler::GetPreparedArtifact(*handle).spirv.Words());\n'
old='            return OutputSpirv(path, ShaderRecompiler::GetPreparedArtifact(*handle).spirv);\n'
a=new if new in s else old; assert s.count(a)==1
w='.spirv.Words()' if a is new else '.spirv'
h='''            if (const char* mode = std::getenv("REPLAY_FREEZE")) {
                const auto view = ShaderRecompiler::GetPreparedArtifact(*handle)WORDS;
                const std::vector<std::uint32_t> in(view.begin(), view.end());
                std::map<std::uint32_t, std::uint32_t> spec;
                for (std::size_t c = 5; c < in.size();) { const auto n = in[c] >> 16u; if ((in[c] & 0xffffu) == 71u && n == 4u && in[c + 2u] == 1u) spec.emplace(in[c + 1u], in[c + 3u]); c += n; }
                std::size_t points = 0;
                std::vector<std::uint32_t> frozen(in.begin(), in.begin() + 5);
                for (std::size_t c = 5; c < in.size();) {
                    const auto n = in[c] >> 16u; const auto op = in[c] & 0xffffu;
                    if (op == 71u && n == 4u && in[c + 2u] == 1u) { c += n; continue; }
                    if (op == 50u && n == 4u) {
                        auto value = in[c + 3u];
                        const auto id = spec.find(in[c + 2u]);
                        if (id != spec.end() && id->second >= 58752u && id->second < 58752u + 32u) { ++points; if (std::string(mode) == "snap") value = 1u; }
                        frozen.insert(frozen.end(), {(4u << 16u) | 43u, in[c + 1u], in[c + 2u], value});
                    } else if ((op == 48u || op == 49u) && n == 3u) frozen.insert(frozen.end(), {(3u << 16u) | (op == 48u ? 41u : 42u), in[c + 1u], in[c + 2u]});
                    else frozen.insert(frozen.end(), in.begin() + c, in.begin() + c + n);
                    c += n;
                }
                const auto special = ShaderRecompiler::SpecializeSpirv(frozen);
                std::printf("  filled in (%s): %zu SPIR-V words, %zu point-sample constants\\n", mode, special.size(), points);
                return OutputSpirv(path, special);
            }
'''.replace('WORDS',w)
s=s.replace(a,h+a); s='#include "SpirvBackend/SpirvSpecialization.hpp"\n#include <cstdlib>\n#include <map>\n#include <string>\n'+s
open(p,'w').write(s)
