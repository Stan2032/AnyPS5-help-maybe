#include "SpirvBackend/SpirvBufferFormat.hpp"
#include <bit>
#include <cstdio>
#include <map>
#include <string>
using namespace ShaderRecompiler;
int main() {
    std::map<std::uint32_t, std::string> by; int thrown = 0, wrong = 0;
    for (std::uint32_t code = 0; code < 512; ++code) {
        try {
            const auto kind = StoreQuantizeKind(code); const auto want = StoreQuantizeValues(code);
            const auto got = kind == 0u ? StoreQuantizeValues(0u) : StoreQuantizeValues(static_cast<std::uint32_t>(StoreQuantizeFormats[kind - 1u]));
            if (got != want) { ++wrong; std::printf("code %u kind %u words differ\n", code, kind); }
            if (kind) by[kind] += " " + std::to_string(code);
        } catch (const std::exception& e) { ++thrown; std::printf("%s\n", e.what()); }
    }
    for (auto& [k, v] : by) std::printf("kind %u:%s\n", k, v.c_str());
    std::printf("512 codes, %d throw, %d differ\n", thrown, wrong);
}
