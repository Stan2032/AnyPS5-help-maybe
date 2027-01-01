#include "prx/libSceAgcDriver/Execution/include/VulkanDevice.hpp"
#include "prx/libSceAgcDriver/Graphics/include/Draw.hpp"
#include "Recompiler.hpp"
#include "VulkanTestDevice.hpp"
#include "ExecutionHelpers.hpp"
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
            std::vector<std::uint32_t> userData(8, 0u);
            const auto input = BufferDescriptor(Input.data(), static_cast<std::uint32_t>(Input.size() * 4u));
            const auto output = BufferDescriptor(Output.data(), static_cast<std::uint32_t>(Output.size() * 4u));
            std::copy(input.begin(), input.end(), userData.begin());
            std::copy(output.begin(), output.end(), userData.begin() + 4);
            const std::span<const std::uint32_t> words(code);
            const std::array<ShaderRecompiler::MemoryRegion, 2> memory{{{reinterpret_cast<std::uintptr_t>(code.data()), std::as_bytes(words)}, {reinterpret_cast<std::uintptr_t>(Input.data()), std::as_bytes(std::span<const std::uint32_t>(Input))}}};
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
