p='core/libs/prx/libSceAgcDriver/tests/SplitTableCall.cpp'; s=open(p).read()
# timer after the far-caller checks: same loop, padded with s_mov_b32 s90, 0
anchor='    for (const bool wholeFar : {false, true}) Check(!MergeTableCalls(farProgram'
i=s.index(anchor)
bench='''    if (std::getenv("BENCH29281") != nullptr) {
        const auto ms = [](auto&& work, int rounds) {
            const auto start = std::chrono::steady_clock::now();
            for (int round = 0; round < rounds; ++round) work();
            return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count() / rounds;
        };
        for (const std::size_t pad : {0u, 1000u, 4000u, 12000u}) {
            auto padded = loop;
            padded.insert(padded.end(), pad, 0xbeda0380u);
            padded.insert(padded.end(), loop.begin(), loop.end());
            padded.push_back(0xbf810000u);
            const auto paddedProgram = RdnaInstructionDecoder{}.Decode(padded);
            const auto paddedCalls = FindTableCalls(paddedProgram, SwappcInfo{false, 0u, 16u});
            std::printf("BENCH instructions=%zu sites=%zu site_check_ms=%.3f\\n", paddedProgram.instructions.size(), paddedCalls.size(), ms([&] { std::string why; (void)TableCallSitesMergeable(paddedProgram, paddedCalls, why); }, 20));
        }
        for (const std::size_t count : {16u, 64u, 2000u}) {
            std::vector<TableCallee> many;
            for (std::size_t index = 0; index < count; ++index) {
                auto callee = callees[index % callees.size()];
                callee.code.insert(callee.code.begin(), 200u, 0xbeda0380u);
                many.push_back(callee);
            }
            std::string why;
            const bool ok = MergeTableCalls(openProgram, openCalls, many, false, why).has_value();
            std::printf("BENCH callees=%zu merged=%d merge_ms=%.3f %s\\n", count, ok, ms([&] { std::string reason; (void)MergeTableCalls(openProgram, openCalls, many, false, reason); }, 5), why.substr(0, 60).c_str());
        }
        std::exit(0);
    }
'''
s=s[:i]+bench+s[i:]
s=s.replace('#include <array>','#include <array>\n#include <chrono>\n#include <cstdlib>',1) if '#include <chrono>' not in s else s
open(p,'w').write(s); print('chrono' in s)
