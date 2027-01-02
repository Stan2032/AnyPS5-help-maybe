#include "prx/libSceAgcDriver/Execution/include/ShaderMemory.hpp"
#include "prx/libSceAgcDriver/Execution/include/VulkanDevice.hpp"
#include "Recompiler.hpp"
#include "VulkanTestDevice.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <span>
#include <string>

namespace {

using AgcDriver::Graphics::Require;
using ShaderRecompiler::ShaderStage;

constexpr std::uint32_t Lanes = 32;
constexpr std::uint32_t Format8888UNorm = 56;
constexpr std::uint32_t Type2D = 9;
constexpr std::uint32_t Untouched = 0xdeadbeefu;
constexpr std::array<std::uint32_t, 4> Texels{0x20u, 0x60u, 0xa0u, 0xe0u};

alignas(256) std::array<std::array<std::uint8_t, 256>, Texels.size()> Textures{};
alignas(256) std::array<std::array<std::uint32_t, 8>, Texels.size()> Table{};
alignas(256) std::array<std::uint32_t, 4> Output{};
alignas(256) std::array<std::uint32_t, 4> Keys{};
alignas(256) std::array<std::uint32_t, 16> Root{};

alignas(256) constexpr std::array<std::uint32_t, 24> SumCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xe0300000u, 0x80030a00u, 0xbf8c0000u, 0x7e20050au, 0x8f108510u, 0x8010a010u, 0xf42c0502u,
    0x20000000u, 0xbf8c0000u, 0xf0001f08u, 0x00050008u, 0xbf8c0000u, 0xe0700000u, 0x80020000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 34> JoinCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xe0300000u, 0x80030a00u, 0xbf8c0000u, 0x7e20050au, 0xe0300004u, 0x80030a00u, 0xbf8c0000u,
    0x7e22050au, 0xe0300008u, 0x80030a00u, 0xbf8c0000u, 0x7e24050au, 0x8f108510u, 0xbf068012u, 0xbf850001u,
    0x8f108511u, 0xf42c0502u, 0x20000000u, 0xbf8c0000u, 0xf0001f08u, 0x00050008u, 0xbf8c0000u, 0xe0700000u,
    0x80020000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 24> LoopCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xbe900380u, 0xf42c0502u, 0x20000000u, 0xbf8c0000u, 0xf0001f08u, 0x00050008u, 0xbf8c0000u,
    0x90118310u, 0xe0700000u, 0x11020000u, 0x8010a010u, 0xbf07ff10u, 0x00000080u, 0xbf85fff3u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 29> UnscaledCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xe0300000u, 0x80030a00u, 0xbf8c0000u, 0x7e20050au, 0xe0300008u, 0x80030a00u, 0xbf8c0000u,
    0x7e24050au, 0xbf068012u, 0xbf850001u, 0xbe9003c0u, 0xf42c0502u, 0x20000000u, 0xbf8c0000u, 0xf0001f08u,
    0x00050008u, 0xbf8c0000u, 0xe0700000u, 0x80020000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 25> SubtractCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xe0300000u, 0x80030a00u, 0xbf8c0000u, 0x7e20050au, 0x8f108510u, 0x8010ff10u, 0xffffffe0u,
    0xf42c0502u, 0x20000000u, 0xbf8c0000u, 0xf0001f08u, 0x00050008u, 0xbf8c0000u, 0xe0700000u, 0x80020000u,
    0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 34> TwoLoadsCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xe0304000u, 0x80030a00u, 0xe0304004u, 0x80030b00u, 0xbf8c0000u, 0xe0704000u, 0x80030b00u,
    0xbf8c0000u, 0xbbfd0000u, 0xe0304000u, 0x80030c00u, 0xbf8c0000u, 0x34141485u, 0x34181885u, 0x4a14190au,
    0x7e20050au, 0xf42c0502u, 0x20000000u, 0xbf8c0000u, 0xf0001f08u, 0x00050008u, 0xbf8c0000u, 0xe0700000u,
    0x80020000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 37> PointerCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xe0300000u, 0x80030a00u, 0xbf8c0000u, 0x7e20050au, 0xe0300004u, 0x80030a00u, 0xbf8c0000u,
    0x7e22050au, 0xe0300008u, 0x80030a00u, 0xbf8c0000u, 0x7e24050au, 0x8705ff05u, 0x0000ffffu, 0x8f108510u,
    0xbf068012u, 0xbf850001u, 0x8f108511u, 0x8010a010u, 0xf40c0502u, 0x20000000u, 0xbf8c0000u, 0xf0001f08u,
    0x00050008u, 0xbf8c0000u, 0xe0700000u, 0x80020000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 26> CarryCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080300u, 0xfa000020u, 0xbf8c0000u, 0x7e100280u,
    0x7e120280u, 0xe0300000u, 0x80030a00u, 0xbf8c0000u, 0x7e20050au, 0x8f108510u, 0x8011ff10u, 0xffffffe0u,
    0x82108010u, 0xf42c0502u, 0x20000000u, 0xbf8c0000u, 0xf0001f08u, 0x00050008u, 0xbf8c0000u, 0xe0700000u,
    0x80020000u, 0xbf810000u,
};

std::array<std::uint32_t, 8> ImageDescriptor(const std::array<std::uint8_t, 256>& texture) {
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(texture.data()));
    return {static_cast<std::uint32_t>(address >> 8u), static_cast<std::uint32_t>((address >> 40u) & 0xffu) | (Format8888UNorm << 20u) | (3u << 30u), 3u << 14u, 0xfacu | (Type2D << 28u), 0u, 0u, 0u, 0u};
}

std::array<std::uint32_t, 4> BufferDescriptor(const void* base, std::uint32_t bytes) {
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(base));
    return {static_cast<std::uint32_t>(address), static_cast<std::uint32_t>((address >> 32u) & 0xffffu), bytes, 0x30027facu};
}

template <std::size_t CodeWords>
std::array<std::uint32_t, 4> Run(AgcDriver::VulkanDevice& device, const std::array<std::uint32_t, CodeWords>& code, std::array<std::uint32_t, 4> keys) {
    for (std::size_t entry = 0; entry < Texels.size(); entry++) {
        Textures[entry].fill(static_cast<std::uint8_t>(Texels[entry]));
        Table[entry] = ImageDescriptor(Textures[entry]);
    }
    Output.fill(Untouched);
    Keys = keys;
    const auto table = BufferDescriptor(Table.data(), static_cast<std::uint32_t>(sizeof(Table)));
    const auto output = BufferDescriptor(Output.data(), static_cast<std::uint32_t>(sizeof(Output)));
    const auto index = BufferDescriptor(Keys.data(), static_cast<std::uint32_t>(sizeof(Keys)));
    Root = {};
    std::copy(table.begin(), table.end(), Root.begin());
    std::copy(output.begin(), output.end(), Root.begin() + 4);
    std::copy(index.begin(), index.end(), Root.begin() + 8);
    const auto root = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(Root.data()));
    const std::array<std::uint32_t, 2> userData{static_cast<std::uint32_t>(root), static_cast<std::uint32_t>(root >> 32u)};
    const std::span<const std::uint32_t> span(code);
    const ShaderRecompiler::ShaderComputeStageInfo compute{{Lanes, 1, 1}, 0u, {false, false, false}, false, 1};
    ShaderRecompiler::RecompileRequest request{
        {ShaderStage::Compute, reinterpret_cast<std::uintptr_t>(span.data()), span, 0, {}},
        {32, 0, userData, compute, std::nullopt, std::nullopt, {}},
        device.Target(),
        {0, 0, 0, 128}
    };
    AgcDriver::ShaderMemory memory({});
    const auto capture = memory.Capture(request);
    const auto regions = memory.Regions();
    request.context.memory = regions;
    const auto result = ShaderRecompiler::Recompile(request, *capture);
    device.Dispatch(*result, 1, 1, 1, {}, reinterpret_cast<std::uintptr_t>(span.data()));
    device.WaitIdle();
    return Output;
}

void RequireTexel(std::uint32_t word, std::size_t entry, const std::string& what) {
    const auto expected = static_cast<float>(Texels[entry]) / 255.0f;
    Require(std::fabs(std::bit_cast<float>(word) - expected) < 0.001f, "table offsets: " + what + " did not read entry " + std::to_string(entry) + " (word " + std::to_string(word) + ")");
}

template <std::size_t CodeWords>
void RequireRefused(AgcDriver::VulkanDevice& device, const std::array<std::uint32_t, CodeWords>& code, std::array<std::uint32_t, 4> keys, const std::string& what) {
    std::string refusal;
    try {
        static_cast<void>(Run(device, code, keys));
    } catch (const std::exception& error) {
        refusal = error.what();
    }
    Require(refusal.find("GetImageResource dword 0 is not a valid runtime value") != std::string::npos, "table offsets: " + what + " was not refused: " + refusal);
}

void RunTests(AgcDriver::VulkanDevice& device) {
    for (std::uint32_t key = 0; key + 1u < Texels.size(); key++) {
        RequireTexel(Run(device, SumCode, {key, 0u, 0u, 0u})[0], key + 1u, "s_add_u32 of 32 to the scaled key " + std::to_string(key));
    }
    for (std::uint32_t second = 0; second < 2u; second++) {
        RequireTexel(Run(device, JoinCode, {3u, 1u, second, 0u})[0], second == 0u ? 3u : 1u, "an offset that two paths scale, path " + std::to_string(second));
    }
    const auto loop = Run(device, LoopCode, {});
    for (std::size_t entry = 0; entry < Texels.size(); entry++) RequireTexel(loop[entry], entry, "a loop that adds 32 to the offset, pass " + std::to_string(entry));
    for (std::uint32_t key = 1; key < Texels.size(); key++) {
        RequireTexel(Run(device, SubtractCode, {key, 0u, 0u, 0u})[0], key - 1u, "s_add_u32 of -32 to the scaled key " + std::to_string(key));
    }
    for (const auto& keys : {std::array<std::uint32_t, 2>{1u, 2u}, {2u, 1u}, {0u, 1u}}) {
        RequireTexel(Run(device, TwoLoadsCode, {keys[0], keys[1], 0u, 0u})[0], keys[0] + keys[1], "the sum of two keys loaded from one address around a store, " + std::to_string(keys[0]) + " and " + std::to_string(keys[1]));
    }
    for (std::uint32_t second = 0; second < 2u; second++) {
        RequireTexel(Run(device, PointerCode, {2u, 0u, second, 0u})[0], second == 0u ? 3u : 1u, "an s_load offset that two paths scale, path " + std::to_string(second));
    }
    RequireRefused(device, UnscaledCode, {32u, 0u, 0u, 0u}, "an offset that one path leaves unscaled");
    RequireRefused(device, CarryCode, {0u, 0u, 0u, 0u}, "a scaled key plus the carry of an s_add_u32");
}

}

int main() {
    try {
        const auto device = OpenVulkanTestDevice();
        if (!device) return VulkanTestSkipped;
        RunTests(*device);
        std::puts("table offset tests passed");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
