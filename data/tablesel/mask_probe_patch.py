import sys,re
p=sys.argv[1]; s=open(p).read()
i=s.index('void RunStoreFormatTests('); j=s.index('\nvoid ',i+10); f=s[i:j]
def r(a,b,n=1):
    global f
    assert f.count(a)==n,(a,f.count(a)); f=f.replace(a,b)
r('for (const auto dmask : {0xfu, 0x5u}) {','std::uint32_t wrong = 0;\n    const char* only = std::getenv("PROBE_MASKS");\n    const std::uint32_t masks = only != nullptr ? static_cast<std::uint32_t>(std::strtoul(only, nullptr, 0)) : 0xffffu;\n    for (std::uint32_t dmask = 1u; dmask < 16u; ++dmask) {\n        if (((masks >> dmask) & 1u) == 0u) continue;')
f=re.sub(r'std::array<std::array<std::uint32_t, 32>, \d+> programs',r'std::array<std::array<std::uint32_t, 32>, 32> programs',f)
f,n=re.subn(r'const auto slot = dmask == 0x5u \? 2u : 0u;','const auto slot = dmask * 2u;',f); assert n==1
m=re.search(r'for \(std::size_t byte = 0; byte < direct\.size\(\); \+\+byte\) Require\(.*?\);\n',f); assert m
f=f.replace(m[0],'const auto miss = std::ranges::mismatch(direct, stored);\n            if (miss.in1 != direct.end()) { if (++wrong <= 12u) std::printf("MISMATCH %s byte %zu direct %02x table %02x\\n", what.c_str(), static_cast<std::size_t>(miss.in1 - direct.begin()), *miss.in1, *miss.in2); }\n')
f,n=re.subn(r'if \(half\) continue;\n','',f); print('half-continue removed',n)
m=re.search(r'for \(const auto format : \{6u, 22u[^}]*\}\)',f); assert m
f=f.replace(m[0],'for (const auto format : formats)')
k=f.rindex('std::printf("image table store'); f=f[:k]+'std::printf("PROBE half=%d compared=%u wrong=%u\\n", half ? 1 : 0, compared, wrong);\n    Require(wrong == 0u, "probe mismatches");\n    '+f[k:]
s=s[:i]+f+s[j:]; open(p,'w').write(s)
s=open(p).read(); i=s.index('void RunStoreFormatTests('); j=s.index('\nvoid ',i+10); f=s[i:j]
m=re.search(r'for \(const auto selectors : \{0xfacu[^}]*\}\) \{\n',f); assert m
h=m[0].replace('const auto selectors','const auto wanted')
f=f.replace(m[0],h+'''                auto selectors = wanted;
                const bool three = format == 30u || format == 36u || format == 37u || format == 43u;
                for (std::uint32_t component = 0; three && component < 4u; ++component) {
                    if (((selectors >> (component * 3u)) & 7u) == 7u) selectors ^= 6u << (component * 3u);
                }
'''); s=s[:i]+f+s[j:]; open(p,'w').write(s)
