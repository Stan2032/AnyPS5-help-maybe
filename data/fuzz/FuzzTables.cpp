#include "prx/libSceAgcDriver/Execution/include/VulkanDevice.hpp"
#include "prx/libSceAgcDriver/Graphics/include/Draw.hpp"
#include "Recompiler.hpp"
#include "VulkanTestDevice.hpp"
#include "ExecutionHelpers.hpp"
#include "prx/libc/include/GuestAllocations.hpp"
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <iterator>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using ShaderRecompiler::ShaderStage;
constexpr std::uint32_t MaxThreads = 64;
constexpr std::uint32_t InWords = 8;
constexpr std::uint32_t OutWords = 64;
alignas(256) std::array<std::uint32_t, MaxThreads * InWords> Input{};
alignas(256) std::array<std::uint32_t, MaxThreads * OutWords> Output{};
struct alignas(65536) Tables { std::array<std::array<std::uint32_t, 8>, 8> images{}; std::array<std::array<std::uint32_t, 4>, 8> buffers{}; alignas(256) std::array<std::array<std::uint32_t, 64>, 8> texels{}; alignas(65536) char end[1]; } Heap;
auto& Texels = Heap.texels;
std::array<std::uint32_t, 8> Image(std::uint32_t texture) {
    const auto address = reinterpret_cast<std::uintptr_t>(Texels[texture].data());
    return {static_cast<std::uint32_t>(address >> 8u), static_cast<std::uint32_t>(address >> 40u) | (20u << 20u) | (3u << 30u), 7u, 0x90000facu, 0u, 0u, 0u, 0u};
}
std::array<std::uint32_t, 4> Table(const void* pointer, std::uint32_t stride, std::uint32_t records) {
    const auto address = reinterpret_cast<std::uintptr_t>(pointer);
    return {static_cast<std::uint32_t>(address), static_cast<std::uint32_t>(address >> 32u) | (stride << 16u), records, 0x01016facu};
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
    std::size_t at = 0;
    const std::uint32_t count = data.at(at++);
    std::copy_n(data.begin() + at, Input.size(), Input.begin());
    at += Input.size();
    GuestAllocations::Mutation().Add(&Heap, 65536, true, true, true);
    for (std::uint32_t t = 0; t < 8; ++t) {
        for (std::uint32_t x = 0; x < 64; ++x) Texels[t][x] = 0x1000u * (t + 1u) + x;
        Heap.images[t] = Image(t);
        Heap.buffers[t] = BufferDescriptor(Texels[t].data(), 256u);
    }
    std::vector<std::vector<std::uint32_t>> keep;
    const auto put = [&](const void* p, std::size_t n) { out.write(static_cast<const char*>(p), static_cast<std::streamsize>(n)); };
    for (std::uint32_t index = 0; index < count; ++index) {
        const std::uint32_t wave = data.at(at++);
        const std::uint32_t size = data.at(at++);
        keep.emplace_back(data.begin() + at, data.begin() + at + size);
        at += size;
        const auto& code = keep.back();
        std::uint32_t status = 0;
        std::string message;
        Output.fill(0xdeadbeefu);
        try {
            std::fprintf(stderr, "\n@@%u\n", index);
            std::vector<std::uint32_t> userData(16, 0u);
            const auto images = Table(Heap.images.data(), 32u, 8u);
            const auto buffers = Table(Heap.buffers.data(), 16u, 8u);
            std::copy(images.begin(), images.end(), userData.begin() + 8);
            std::copy(buffers.begin(), buffers.end(), userData.begin() + 12);
            const auto input = BufferDescriptor(Input.data(), static_cast<std::uint32_t>(Input.size() * 4u));
            const auto output = BufferDescriptor(Output.data(), static_cast<std::uint32_t>(Output.size() * 4u));
            std::copy(input.begin(), input.end(), userData.begin());
            std::copy(output.begin(), output.end(), userData.begin() + 4);
            const std::span<const std::uint32_t> words(code);
            const std::array<ShaderRecompiler::MemoryRegion, 3> memory{{{reinterpret_cast<std::uintptr_t>(&Heap), std::as_bytes(std::span(&Heap, 1u))}, {reinterpret_cast<std::uintptr_t>(code.data()), std::as_bytes(words)}, {reinterpret_cast<std::uintptr_t>(Input.data()), std::as_bytes(std::span<const std::uint32_t>(Input))}}};
            const ShaderRecompiler::ShaderComputeStageInfo compute{{wave, 1, 1}, 0u, {false, false, false}, false, 1};
            ShaderRecompiler::RecompileRequest request{
                {ShaderStage::Compute, reinterpret_cast<std::uintptr_t>(code.data()), words, 0, {}},
                {wave, 0, userData, compute, std::nullopt, std::nullopt, memory},
                device->Target(),
                {0, 0, 0, 128}
            };
            request.useCache = false;
            const auto result = ShaderRecompiler::Recompile(request);
            device->Dispatch(result, 1, 1, 1, {}, reinterpret_cast<std::uintptr_t>(code.data()));
            device->WaitIdle();
        } catch (const std::exception& error) {
            status = 1;
            message = error.what();
        }
        message = message.substr(0, message.find("\nRecompileRequest"));
        message.resize((std::min<std::size_t>(message.size(), 400) + 3u) & ~std::size_t{3}, ' ');
        const std::uint32_t length = static_cast<std::uint32_t>(message.size());
        put(&status, 4);
        put(&length, 4);
        put(message.data(), length);
        put(Output.data(), sizeof(Output));
    }
    std::printf("ran %u\n", count);
    return 0;
}
