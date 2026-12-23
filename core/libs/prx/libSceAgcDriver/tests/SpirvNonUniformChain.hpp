#ifndef CORE_LIBS_PRX_LIBSCEAGCDRIVER_TESTS_SPIRVNONUNIFORMCHAIN_HPP
#define CORE_LIBS_PRX_LIBSCEAGCDRIVER_TESTS_SPIRVNONUNIFORMCHAIN_HPP

#include <spirv/unified1/spirv.hpp>
#include <cstddef>
#include <cstdint>
#include <span>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace AgcDriver::Graphics::TestSupport {

struct NonUniformChainScan {
    std::uint32_t tableImages = 0;
    std::uint32_t decoratedTableImages = 0;
};

inline NonUniformChainScan ScanNonUniformChains(std::span<const std::uint32_t> words) {
    std::unordered_map<std::uint32_t, std::size_t> defs;
    std::unordered_set<std::uint32_t> decorated;
    std::vector<std::uint32_t> operands;
    for (std::size_t at = 5u; at < words.size();) {
        const std::uint32_t count = words[at] >> 16u;
        if (count == 0u || count > words.size() - at) return {};
        const auto op = words[at] & 0xffffu;
        if (op == spv::OpDecorate && count >= 3u && words[at + 2u] == spv::DecorationNonUniform) decorated.insert(words[at + 1u]);
        switch (op) {
            case spv::OpAccessChain:
            case spv::OpInBoundsAccessChain:
            case spv::OpLoad:
            case spv::OpCopyObject:
            case spv::OpImage:
            case spv::OpSampledImage:
                if (count >= 4u) defs[words[at + 2u]] = at;
                break;
            default:
                break;
        }
        const bool sampled = (op >= spv::OpImageSampleImplicitLod && op <= spv::OpImageRead) || (op >= spv::OpImageQuerySizeLod && op <= spv::OpImageQuerySamples) ||
            (op >= spv::OpImageSparseSampleImplicitLod && op <= spv::OpImageSparseRead) || op == spv::OpImageTexelPointer;
        if (sampled && count >= 4u) operands.push_back(words[at + 3u]);
        if (op == spv::OpImageWrite && count >= 2u) operands.push_back(words[at + 1u]);
        at += count;
    }
    struct Walk {
        bool table = false;
        bool decorated = true;
    };
    const auto walk = [&](const auto& self, std::uint32_t id, std::uint32_t depth) -> Walk {
        const auto found = defs.find(id);
        if (depth == 0u || found == defs.end()) return {};
        const auto at = found->second;
        const auto op = words[at] & 0xffffu;
        const bool here = decorated.contains(id);
        if (op == spv::OpAccessChain || op == spv::OpInBoundsAccessChain) return {true, here};
        auto result = self(self, words[at + 3u], depth - 1u);
        if (op == spv::OpSampledImage && (words[at] >> 16u) >= 5u) {
            const auto sampler = self(self, words[at + 4u], depth - 1u);
            result = {result.table || sampler.table, result.decorated && sampler.decorated};
        }
        return {result.table, result.decorated && (!result.table || here)};
    };
    NonUniformChainScan scan;
    for (const auto operand : operands) {
        const auto chain = walk(walk, operand, 8u);
        if (!chain.table) continue;
        ++scan.tableImages;
        if (chain.decorated) ++scan.decoratedTableImages;
    }
    return scan;
}

}

#endif
