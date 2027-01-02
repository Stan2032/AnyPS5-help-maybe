#include "prx/libSceAgcDriver/Execution/include/ShaderMemory.hpp"
#include "prx/libSceAgcDriver/Execution/include/VulkanDevice.hpp"
#include "Recompiler.hpp"
#include "VulkanTestDevice.hpp"
#include "prx/libc/include/GuestAllocations.hpp"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>
#include <sys/mman.h>
#include <unistd.h>
#include <vector>

namespace {
using ShaderRecompiler::ShaderStage;
constexpr std::uint32_t Textures = 6;
alignas(256) std::array<std::array<std::uint8_t, 256>, Textures> Texels{};
alignas(256) std::array<std::uint32_t, 64> Output{};
alignas(256) std::array<std::uint32_t, 64> Root{};
alignas(256) std::array<std::array<std::uint32_t, 8>, 10> Records{};
constexpr std::size_t BlockBytes = 65536;
std::uint32_t* MapShared() {
    auto* const raw = static_cast<std::byte*>(mmap(nullptr, BlockBytes * 2, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0));
    auto* const block = reinterpret_cast<std::byte*>((reinterpret_cast<std::uintptr_t>(raw) + BlockBytes - 1) & ~(BlockBytes - 1));
    GuestAllocations::Mutation().Add(block, BlockBytes, true, true, true);
    return reinterpret_cast<std::uint32_t*>(block);
}

std::array<std::uint32_t, 8> ImageDescriptor(const void* texture) {
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(texture));
    return {static_cast<std::uint32_t>(address >> 8u), static_cast<std::uint32_t>((address >> 40u) & 0xffu) | (56u << 20u) | (3u << 30u), 3u << 14u, 0xfacu | (9u << 28u), 0u, 0u, 0u, 0u};
}

std::string Captured(const auto& body) {
    std::fflush(stderr);
    std::FILE* file = std::tmpfile();
    const int saved = dup(fileno(stderr));
    dup2(fileno(file), fileno(stderr));
    std::string error;
    try { body(); } catch (const std::exception& caught) { error = std::string("EXCEPTION ") + caught.what(); }
    std::fflush(stderr);
    dup2(saved, fileno(stderr));
    close(saved);
    std::rewind(file);
    std::string text;
    char buffer[4096];
    for (std::size_t read = 0; (read = std::fread(buffer, 1, sizeof(buffer), file)) != 0;) text.append(buffer, read);
    std::fclose(file);
    return error + text;
}
}

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const auto device = OpenVulkanTestDevice();
    if (!device) return VulkanTestSkipped;
    std::ifstream in(argv[1], std::ios::binary);
    std::vector<char> bytes((std::istreambuf_iterator<char>(in)), {});
    std::vector<std::uint32_t> data(bytes.size() / 4u);
    std::copy_n(bytes.data(), data.size() * 4u, reinterpret_cast<char*>(data.data()));
    std::ofstream out(argv[2], std::ios::binary);
    for (std::uint32_t texture = 0; texture < Textures; texture++) for (std::uint32_t texel = 0; texel < 64u; texel++) std::fill_n(Texels[texture].begin() + texel * 4u, 4u, static_cast<std::uint8_t>(10u + texture * 16u + (texel & 3u) * 4u));
    for (std::uint32_t texture = 0; texture < 5u; texture++) Records[texture] = ImageDescriptor(Texels[texture].data());
    Records[5] = {};
    Records[6] = {2u | 2u << 3u | 2u << 6u, 0u, 0u, 0u, 0u, 0u, 0u, 0u};
    Records[7] = {1u | 1u << 3u | 1u << 6u, 0u, 0u, 0u, 0u, 0u, 0u, 0u};
    const auto address = [](const void* p) { return static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(p)); };
    std::uint32_t* const shared = MapShared();
    for (std::uint32_t k = 0; k < 2u; k++) {
        std::fill_n(shared + k * 1024u, 64u, k == 0u ? 0x3f800000u : 0x40000000u);
        const auto base = address(shared + k * 1024u);
        Records[8u + k] = {static_cast<std::uint32_t>(base), static_cast<std::uint32_t>(base >> 32u) & 0xffffu, 256u, 0x30027facu, 0u, 0u, 0u, 0u};
    }
    std::uint32_t* const table = shared + 2048u;
    for (std::uint32_t record = 0; record < 10u; record++) std::copy(Records[record].begin(), Records[record].end(), table + record * 8u);
    std::size_t at = 0;
    const std::uint32_t count = data.at(at++);
    std::vector<std::vector<std::uint32_t>> keep;
    for (std::uint32_t index = 0; index < count; ++index) {
        const std::uint32_t size = data.at(at++);
        keep.emplace_back(data.begin() + at, data.begin() + at + size);
        at += size;
        const auto& code = keep.back();
        const std::uint32_t runs = data.at(at++);
        for (std::uint32_t run = 0; run < runs; run++) {
            Root = {};
            std::copy_n(data.begin() + at, 4u, Root.begin());
            const std::uint32_t nulls = data.at(at + 4u);
            at += 5u;
            const auto output = address(Output.data());
            const std::array<std::uint32_t, 4> buffer{static_cast<std::uint32_t>(output), static_cast<std::uint32_t>(output >> 32u) & 0xffffu, static_cast<std::uint32_t>(sizeof(Output)), 0x30027facu};
            std::copy(buffer.begin(), buffer.end(), Root.begin() + 4);
            const auto direct = ImageDescriptor(Texels[5].data());
            std::copy(direct.begin(), direct.end(), Root.begin() + 16);
            for (std::uint32_t record = 0; record < Records.size(); record++) {
                const std::uint64_t pointer = (nulls >> record & 1u) != 0u ? 0u : address(Records[record].data());
                Root[24u + record * 2u] = static_cast<std::uint32_t>(pointer);
                Root[25u + record * 2u] = static_cast<std::uint32_t>(pointer >> 32u);
            }
            const auto base = address(table);
            const std::array<std::uint32_t, 6> tail{static_cast<std::uint32_t>(base), static_cast<std::uint32_t>(base >> 32u) & 0xffffu, 256u, 0x30027facu, 64u, 32u};
            std::copy(tail.begin(), tail.end(), Root.begin() + 48);
            const char* const junk = std::getenv("JUNK");
            const std::string mode = junk == nullptr ? "" : junk;
            if (mode == "null") std::fill_n(Root.begin() + 48, 4, 0u);
            if (mode == "unmapped") { Root[48] = 0x10000000u; Root[49] = (Root[49] & 0xffff0000u) | 0x5u; }
            if (mode == "range") { Root[52] = 4096u; Root[53] = 4096u; }
            if (mode == "huge") { Root[52] = 0xfffffff0u; Root[53] = 0xfffffff0u; }
            if (mode == "rubbish") std::fill_n(table, 64u, 0xdeadbeefu);
            if (mode == "float") std::fill_n(table, 64u, 0x3f800000u);
            if (mode == "random") for (std::uint32_t word = 0, state = 12345u; word < 64u; word++) table[word] = state = state * 1664525u + 1013904223u;
            if (mode == "dangling") for (std::uint32_t record = 0; record < 8u; record++) { table[record * 8u] = 0x00500000u; table[record * 8u + 1u] &= ~0xffu; }
            if (mode == "zero") std::fill_n(table, 64u, 0u);
            Output.fill(0xdeadbeefu);
            std::uint32_t status = 0;
            auto log = Captured([&] {
                const std::array<std::uint32_t, 4> userData{static_cast<std::uint32_t>(address(Root.data())), static_cast<std::uint32_t>(address(Root.data()) >> 32u), 64u, 32u};
                const ShaderRecompiler::ShaderComputeStageInfo compute{{32, 1, 1}, 0u, {false, false, false}, false, 1};
                ShaderRecompiler::RecompileRequest request{
                    {ShaderStage::Compute, reinterpret_cast<std::uintptr_t>(code.data()), code, 0, {}},
                    {32, 0, userData, compute, std::nullopt, std::nullopt, {}},
                    device->Target(),
                    {0, 0, 0, 128}
                };
                status = 1;
                AgcDriver::ShaderMemory memory({});
                const auto capture = memory.Capture(request);
                const auto regions = memory.Regions();
                request.context.memory = regions;
                const auto result = ShaderRecompiler::Recompile(request, *capture);
                status = 2;
                device->Dispatch(*result, 1, 1, 1, {}, reinterpret_cast<std::uintptr_t>(code.data()));
                device->WaitIdle();
                status = 0;
            });
            if (const char* full = std::getenv("PF_LOG")) { std::ofstream(full, std::ios::app) << "#### program " << index << " run " << run << "\n" << log << "\n"; }
            if (const auto request = log.find("\nRecompileRequest"); request != std::string::npos) log.resize(request);
            log.resize((std::min<std::size_t>(log.size(), 4000) + 3u) & ~std::size_t{3}, ' ');
            const std::uint32_t length = static_cast<std::uint32_t>(log.size());
            const auto put = [&](const void* p, std::size_t n) { out.write(static_cast<const char*>(p), static_cast<std::streamsize>(n)); };
            put(&status, 4);
            put(Output.data(), 16);
            put(&length, 4);
            put(log.data(), length);
        }
        out.flush();
    }
    std::printf("ran %u\n", count);
    return 0;
}
