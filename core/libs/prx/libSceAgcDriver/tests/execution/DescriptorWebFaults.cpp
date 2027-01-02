#include "prx/libSceAgcDriver/Execution/include/ShaderMemory.hpp"
#include "prx/libSceAgcDriver/Execution/include/VulkanDevice.hpp"
#include "Recompiler.hpp"
#include "VulkanTestDevice.hpp"
#include "tests/TemporaryFile.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <span>
#include <string>
#include <vector>
#ifdef _WIN32
#include <io.h>
#else
#include <unistd.h>
#endif

namespace {

using AgcDriver::Graphics::Require;
using ShaderRecompiler::ShaderStage;

constexpr std::uint32_t Lanes = 32;
constexpr std::uint32_t Format8888UNorm = 56;
constexpr std::uint32_t UndefinedFormat = 300;
constexpr std::uint32_t Type2D = 9;
constexpr std::uint32_t ValidSelector = 0;
constexpr std::uint32_t FoldedSelector = 1;
constexpr std::uint32_t BufferDataSelector = 4;
constexpr std::uint32_t SecondSelector = 2;
constexpr std::uint32_t Untouched = 0xdeadbeefu;
constexpr std::uint32_t FirstTexel = 0xffu;
constexpr std::uint32_t SecondTexel = 0x80u;
constexpr std::uint32_t ThirdTexel = 0x40u;
constexpr std::uint32_t UnmappedReason = 1;
constexpr std::uint32_t DescriptorReason = 8;

alignas(256) std::array<std::uint8_t, 256> FirstTexture{};
alignas(256) std::array<std::uint8_t, 256> SecondTexture{};
alignas(256) std::array<std::uint8_t, 256> ThirdTexture{};
alignas(256) std::array<std::uint32_t, 4> Output{};
alignas(256) std::array<std::uint32_t, 64> Root{};

constexpr std::uint32_t Format32UInt = 20;
constexpr std::uint32_t TableStride = 48;
constexpr std::uint32_t TableTexel = 0x1234u;

alignas(256) std::array<std::uint32_t, 64 * 4> TableTexels{};
alignas(256) std::array<std::uint32_t, TableStride / 4> Table{};
alignas(256) std::array<std::uint32_t, 8> Keys{};

alignas(256) constexpr std::array<std::uint32_t, 24> WebCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf40c0200u, 0xfa000000u,
    0xbf8cc07fu, 0xbf068010u, 0xbf850007u, 0xbf068110u, 0xbf850004u, 0xf40c0200u, 0xfa000060u, 0xbf8cc07fu,
    0xbf820001u, 0xbe8e1f00u, 0xf09c0f08u, 0x00a20000u, 0xbf8c3f70u, 0xe0700000u, 0x80060000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 25> NoLaneWebCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf40c0200u, 0xfa000000u,
    0xbf8cc07fu, 0xbf068010u, 0xbf850007u, 0xbf068110u, 0xbf850004u, 0xf40c0200u, 0xfa000060u, 0xbf8cc07fu,
    0xbf820001u, 0xbe8e1f00u, 0xbefe0380u, 0xf09c0f08u, 0x00a20000u, 0xbf8c3f70u, 0xe0700000u, 0x80060000u,
    0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 50> TableWebCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080700u, 0xfa000020u, 0x7e200500u, 0x90108510u,
    0x8f118202u, 0x81101110u, 0x8f108210u, 0xf4200444u, 0x20000000u, 0x9312b011u, 0xf42c0802u, 0x24000000u,
    0x360200bfu, 0x7e040280u, 0xf0008f08u, 0x00090401u, 0x7e120202u, 0x34101287u, 0x4a101100u, 0x34101084u,
    0xd8340000u, 0x00000409u,
    0xf4000400u, 0xfa0000d0u, 0xf4080500u, 0xfa0000a0u, 0xf4080600u, 0xfa0000c0u, 0xf40c0200u, 0xfa000080u,
    0xbf8cc07fu, 0xbf068010u, 0xbf850007u, 0xbf068110u, 0xbf850004u, 0xf40c0200u, 0xfa0000e0u, 0xbf8cc07fu,
    0xbf820001u, 0xbe8e1f00u, 0xf09c0f08u, 0x00a20000u, 0xbf8c3f70u, 0xd8340000u, 0x00000009u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 51> TableNoLaneWebCode{
    0xf4080100u, 0xfa000000u, 0xf4080200u, 0xfa000010u, 0xf4080700u, 0xfa000020u, 0x7e200500u, 0x90108510u,
    0x8f118202u, 0x81101110u, 0x8f108210u, 0xf4200444u, 0x20000000u, 0x9312b011u, 0xf42c0802u, 0x24000000u,
    0x360200bfu, 0x7e040280u, 0xf0008f08u, 0x00090401u, 0x7e120202u, 0x34101287u, 0x4a101100u, 0x34101084u,
    0xd8340000u, 0x00000409u,
    0xf4000400u, 0xfa0000d0u, 0xf4080500u, 0xfa0000a0u, 0xf4080600u, 0xfa0000c0u, 0xf40c0200u, 0xfa000080u,
    0xbf8cc07fu, 0xbf068010u, 0xbf850007u, 0xbf068110u, 0xbf850004u, 0xf40c0200u, 0xfa0000e0u, 0xbf8cc07fu,
    0xbf820001u, 0xbe8e1f00u, 0xbefe0380u, 0xf09c0f08u, 0x00a20000u, 0xbf8c3f70u, 0xd8340000u, 0x00000009u,
    0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 48> LaneIndexWebCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf40c0200u, 0xfa000000u,
    0xbf8cc07fu, 0xbf068010u, 0xbf850005u, 0xbf068110u, 0xbf85000cu, 0xf40c0200u, 0xfa000060u, 0xbf8cc07fu,
    0x7e040208u, 0x7e060209u, 0x7e08020au, 0x7e0a020bu, 0x7e0c020cu, 0x7e0e020du, 0x7e10020eu, 0x7e12020fu,
    0xbf820009u, 0x7e040208u, 0x7e060209u, 0x7e08020au, 0x7e0a020bu, 0x7e0c020cu, 0x7e0e020du, 0x7e10020eu,
    0xd7650009u, 0x000100c1u, 0x7e100502u, 0x7e120503u, 0x7e140504u, 0x7e160505u, 0x7e180506u, 0x7e1a0507u,
    0x7e1c0508u, 0x7e1e0509u, 0xf09c0f08u, 0x00a20000u, 0xbf8c3f70u, 0xe0700000u, 0x80060000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 49> NoLaneLaneIndexWebCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf40c0200u, 0xfa000000u,
    0xbf8cc07fu, 0xbf068010u, 0xbf850005u, 0xbf068110u, 0xbf85000cu, 0xf40c0200u, 0xfa000060u, 0xbf8cc07fu,
    0x7e040208u, 0x7e060209u, 0x7e08020au, 0x7e0a020bu, 0x7e0c020cu, 0x7e0e020du, 0x7e10020eu, 0x7e12020fu,
    0xbf820009u, 0x7e040208u, 0x7e060209u, 0x7e08020au, 0x7e0a020bu, 0x7e0c020cu, 0x7e0e020du, 0x7e10020eu,
    0xd7650009u, 0x000100c1u, 0x7e100502u, 0x7e120503u, 0x7e140504u, 0x7e160505u, 0x7e180506u, 0x7e1a0507u,
    0x7e1c0508u, 0x7e1e0509u, 0xbefe0380u, 0xf09c0f08u, 0x00a20000u, 0xbf8c3f70u, 0xe0700000u, 0x80060000u,
    0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 26> BufferDataWebCode = [] {
    std::array<std::uint32_t, 26> code{};
    std::copy_n(WebCode.begin(), 17, code.begin());
    code[10] = 0xbf850009u;
    code[11] = 0xbf068410u;
    code[16] = 0xbf820003u;
    code[17] = 0xf420038cu;
    code[18] = 0x20000000u;
    code[19] = 0xbf8cc07fu;
    std::copy(WebCode.begin() + 18, WebCode.end(), code.begin() + 20);
    return code;
}();

alignas(256) constexpr std::array<std::uint32_t, 27> BufferDataNoLaneWebCode = [] {
    std::array<std::uint32_t, 27> code{};
    std::copy_n(BufferDataWebCode.begin(), 20, code.begin());
    code[20] = 0xbefe0380u;
    std::copy(BufferDataWebCode.begin() + 20, BufferDataWebCode.end(), code.begin() + 21);
    return code;
}();

alignas(256) constexpr std::array<std::uint32_t, 26> SamplerBufferDataWebCode = [] {
    auto code = BufferDataWebCode;
    code[17] = 0xf420050cu;
    return code;
}();

alignas(256) constexpr std::array<std::uint32_t, 27> SamplerBufferDataNoLaneWebCode = [] {
    auto code = BufferDataNoLaneWebCode;
    code[17] = 0xf420050cu;
    return code;
}();

alignas(256) constexpr std::array<std::uint32_t, 25> TwoPointerCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf4080100u, 0xfa0000a0u,
    0xf4040080u, 0xfa0000b0u, 0xbf8c0000u, 0xbf068010u, 0xbf850003u, 0xf40c0203u, 0xfa000000u, 0xbf820002u,
    0xf40c0202u, 0xfa000000u, 0xbf8c0000u, 0xf09c0f08u, 0x00a20000u, 0xbf8c0000u, 0xe0700000u, 0x80060000u,
    0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 31> ThreePointerCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf4080100u, 0xfa0000a0u,
    0xf4040080u, 0xfa0000b0u, 0xbf8c0000u, 0xbf068010u, 0xbf850009u, 0xbf068210u, 0xbf850003u, 0xf40c0201u,
    0xfa000000u, 0xbf820002u, 0xf40c0203u, 0xfa000000u, 0xbe910380u, 0xbf820002u, 0xf40c0202u, 0xfa000000u,
    0xbf8c0000u, 0xf09c0f08u, 0x00a20000u, 0xbf8c0000u, 0xe0700000u, 0x80060000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 33> LaneSamplerPointerCode{
    0xf4000400u, 0xfa000050u, 0xf40c0200u, 0xfa000000u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u,
    0xf4080100u, 0xfa0000a0u, 0xbf8c0000u, 0x7daa0080u, 0xbf068010u, 0xbf850005u, 0xf4000703u, 0xfa00001cu,
    0xbf8c0000u, 0x7e0a021cu, 0xbf820004u, 0xf4000702u, 0xfa00001cu, 0xbf8c0000u, 0x7e0a021cu, 0x340c0a88u,
    0x380c0c15u, 0x7e2a0506u, 0xbf8c0000u, 0xf09c0f08u, 0x00a20000u, 0xbf8c0000u, 0xe0700000u, 0x80060000u,
    0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 79> WaterfallPointerCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf4080100u, 0xfa0000a0u,
    0xbf8c0000u, 0x7d840080u, 0xbf068010u, 0x856a80c1u, 0xbe913c6au, 0xbf88000bu, 0xf40c0202u, 0xfa000000u,
    0xbf8c0000u, 0x7e140208u, 0x7e160209u, 0x7e18020au, 0x7e1a020bu, 0x7e1c020cu, 0x7e1e020du, 0x7e20020eu,
    0x7e22020fu, 0x897e117eu, 0xbf88000bu, 0xf40c0203u, 0xfa000000u, 0xbf8c0000u, 0x7e140208u, 0x7e160209u,
    0x7e18020au, 0x7e1a020bu, 0x7e1c020cu, 0x7e1e020du, 0x7e20020eu, 0x7e22020fu, 0xbefe0311u, 0x7e10050au,
    0x7e12050bu, 0x7e14050cu, 0x7e16050du, 0x7e18050eu, 0x7e1a050fu, 0x7e1c0510u, 0x7e1e0511u, 0x7d841408u,
    0xd4c20012u, 0x00021609u, 0x876a126au, 0xd4c20012u, 0x0002180au, 0x876a126au, 0xd4c20012u, 0x00021a0bu,
    0x876a126au, 0xd4c20012u, 0x00021c0cu, 0x876a126au, 0xd4c20012u, 0x00021e0du, 0x876a126au, 0xd4c20012u,
    0x0002200eu, 0x876a126au, 0xd4c20012u, 0x0002220fu, 0x876a126au, 0xbe923c6au, 0xf09c0f08u, 0x00a21400u,
    0xbf8c0000u, 0x897e127eu, 0xbf89ffdcu, 0xbefe0311u, 0xe0700000u, 0x80061400u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 26> DefaultPointerCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf4080100u, 0xfa0000a0u,
    0xf4040080u, 0xfa0000b0u, 0xbf8c0000u, 0xf40c0202u, 0xfa000000u, 0xbf068210u, 0xbf840002u, 0xf40c0203u,
    0xfa000000u, 0xbf068010u, 0xbf850006u, 0xbf8c0000u, 0xf09c0f08u, 0x00a20000u, 0xbf8c0000u, 0xe0700000u,
    0x80060000u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 43> TwoReadPointerCode{
    0xf4000400u, 0xfa000050u, 0xf4080500u, 0xfa000020u, 0xf4080600u, 0xfa000040u, 0xf4080100u, 0xfa0000a0u,
    0xf4040080u, 0xfa0000b0u, 0xbf8c0000u, 0xf40c0202u, 0xfa000000u, 0xbf0d8010u, 0xbf84000eu, 0xbf0d8110u,
    0xbf840003u, 0xf40c0202u, 0xfa000000u, 0xbf820002u, 0xf40c0203u, 0xfa000000u, 0xbf8c0000u, 0xf09c0f08u,
    0x00a20400u, 0xbf8c0000u, 0xe0700000u, 0x84060400u, 0xbf820001u, 0xbe910380u, 0xbf0d8210u, 0xbf840003u,
    0xf40c0201u, 0xfa000000u, 0xbf820001u, 0xbe910380u, 0xbf8c0000u, 0xf09c0f08u, 0x00a20800u, 0xbf8c0000u,
    0xe0700000u, 0x80060800u, 0xbf810000u,
};

alignas(256) constexpr std::array<std::uint32_t, 30> StorePointerCode{
    0xf4000400u, 0xfa000050u, 0xf4080600u, 0xfa000040u, 0xf4080100u, 0xfa0000a0u, 0xbf8c0000u, 0xbe880480u,
    0xbe8a0480u, 0xbe8c0480u, 0xbe8e0480u, 0x7e020280u, 0x7e0402f0u, 0x7e0602f0u, 0x7e0802f0u, 0x7e0a02f0u,
    0x7e0c02f2u, 0xbf068010u, 0xbf840003u, 0xf40c0202u, 0xfa000000u, 0xbf820001u, 0xbefe0380u, 0xbf8c0000u,
    0xf0201f08u, 0x00020200u, 0xbefe03c1u, 0xe0700000u, 0x80060600u, 0xbf810000u,
};

struct PointerPath {
    std::uint32_t selector;
    std::uint32_t texel;
    std::uint32_t loadPc;
};

class StderrCapture {
public:
    StderrCapture() {
        std::fflush(stderr);
        file = TemporaryFile::Open();
        Require(file != nullptr, "cannot open a temporary file for stderr");
#ifdef _WIN32
        saved = _dup(_fileno(stderr));
        _dup2(_fileno(file), _fileno(stderr));
#else
        saved = dup(fileno(stderr));
        dup2(fileno(file), fileno(stderr));
#endif
    }
    std::string Finish() {
        std::fflush(stderr);
#ifdef _WIN32
        _dup2(saved, _fileno(stderr));
        _close(saved);
#else
        dup2(saved, fileno(stderr));
        close(saved);
#endif
        std::rewind(file);
        std::string text;
        char buffer[4096];
        for (std::size_t read = 0; (read = std::fread(buffer, 1, sizeof(buffer), file)) != 0;) text.append(buffer, read);
        std::fclose(file);
        std::fwrite(text.data(), 1, text.size(), stderr);
        return text;
    }

private:
    std::FILE* file = nullptr;
    int saved = -1;
};

struct Outcome {
    std::string log;
    std::uint32_t word = 0;
    bool imageTable = false;
    bool addressTable = false;
};

std::array<std::uint32_t, 8> ImageDescriptor(const std::array<std::uint8_t, 256>& texture, std::uint32_t format) {
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(texture.data()));
    return {static_cast<std::uint32_t>(address >> 8u), static_cast<std::uint32_t>((address >> 40u) & 0xffu) | (format << 20u) | (3u << 30u), 3u << 14u, 0xfacu | (Type2D << 28u), 0u, 0u, 0u, 0u};
}

std::array<std::uint32_t, 4> BufferDescriptor(const void* base, std::uint32_t bytes) {
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(base));
    return {static_cast<std::uint32_t>(address), static_cast<std::uint32_t>((address >> 32u) & 0xffffu), bytes, 0x30027facu};
}

void FillWeb(std::uint32_t base, std::uint32_t second, std::uint32_t selector) {
    const auto first = ImageDescriptor(FirstTexture, Format8888UNorm);
    const auto other = ImageDescriptor(SecondTexture, second);
    const auto output = BufferDescriptor(Output.data(), static_cast<std::uint32_t>(sizeof(Output)));
    FirstTexture.fill(static_cast<std::uint8_t>(FirstTexel));
    SecondTexture.fill(static_cast<std::uint8_t>(SecondTexel));
    Output.fill(Untouched);
    std::copy(first.begin(), first.end(), Root.begin() + base);
    std::copy(output.begin(), output.end(), Root.begin() + base + 16);
    Root[base + 20] = selector;
    std::copy(other.begin(), other.end(), Root.begin() + base + 24);
}

void FillTable() {
    const auto address = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(TableTexels.data()));
    TableTexels.fill(TableTexel);
    Table = {};
    Table[4] = static_cast<std::uint32_t>(address >> 8u);
    Table[5] = static_cast<std::uint32_t>((address >> 40u) & 0xffu) | (Format32UInt << 20u) | (3u << 30u);
    Table[6] = 15u | (3u << 14u);
    Table[7] = 0xfacu | (Type2D << 28u);
    Keys = {};
    const auto table = BufferDescriptor(Table.data(), static_cast<std::uint32_t>(sizeof(Table)));
    const auto keys = BufferDescriptor(Keys.data(), static_cast<std::uint32_t>(sizeof(Keys)));
    std::copy(table.begin(), table.end(), Root.begin());
    std::copy(keys.begin(), keys.end(), Root.begin() + 4);
}

Outcome Execute(AgcDriver::VulkanDevice& device, std::span<const std::uint32_t> span, bool table) {
    const auto root = static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(Root.data()));
    const std::array<std::uint32_t, 2> userData{static_cast<std::uint32_t>(root), static_cast<std::uint32_t>(root >> 32u)};
    const ShaderRecompiler::ShaderComputeStageInfo compute{{Lanes, 1, 1}, table ? 64u : 0u, {table, false, false}, false, 1};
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
    Outcome outcome;
    for (const auto& binding : result->bindings) {
        outcome.imageTable = outcome.imageTable || binding.role == ShaderRecompiler::DescriptorRole::ImageTableMap;
        outcome.addressTable = outcome.addressTable || binding.role == ShaderRecompiler::DescriptorRole::BdaPagetable;
    }
    StderrCapture log;
    try {
        device.Dispatch(*result, 1, 1, 1, {}, reinterpret_cast<std::uintptr_t>(span.data()));
        device.WaitIdle();
    } catch (...) {
        static_cast<void>(log.Finish());
        throw;
    }
    outcome.log = log.Finish();
    outcome.word = Output[0];
    return outcome;
}

template <std::size_t CodeWords>
Outcome Run(AgcDriver::VulkanDevice& device, const std::array<std::uint32_t, CodeWords>& code, std::uint32_t second, std::uint32_t selector, bool table = false) {
    Root = {};
    if (table) FillTable();
    FillWeb(table ? 32u : 0u, second, selector);
    return Execute(device, code, table);
}

Outcome RunPointers(AgcDriver::VulkanDevice& device, std::span<const std::uint32_t> code, std::uint32_t selector, std::uint32_t nullPaths) {
    constexpr std::array<std::uint32_t, 3> records{0u, 24u, 48u};
    Root = {};
    FillWeb(0u, Format8888UNorm, selector);
    ThirdTexture.fill(static_cast<std::uint8_t>(ThirdTexel));
    const auto third = ImageDescriptor(ThirdTexture, Format8888UNorm);
    std::copy(third.begin(), third.end(), Root.begin() + records[2]);
    for (std::uint32_t path = 0; path < records.size(); path++) {
        const auto address = (nullPaths >> path & 1u) != 0u ? std::uint64_t{0} : static_cast<std::uint64_t>(reinterpret_cast<std::uintptr_t>(Root.data() + records[path]));
        Root[40u + path * 2u] = static_cast<std::uint32_t>(address);
        Root[41u + path * 2u] = static_cast<std::uint32_t>(address >> 32u);
    }
    return Execute(device, code, false);
}

bool Reads(std::uint32_t word, std::uint32_t texel) {
    return std::fabs(std::bit_cast<float>(word) - static_cast<float>(texel) / 255.0f) < 0.001f;
}

bool Faulted(const std::string& log, std::uint32_t pc, std::uint32_t reason = DescriptorReason) {
    char instruction[32];
    std::snprintf(instruction, sizeof(instruction), "instruction=0x%x ", pc);
    return log.find("BDA access failed") != std::string::npos && log.find("reason=" + std::to_string(reason)) != std::string::npos && log.find(instruction) != std::string::npos;
}

bool Clean(const std::string& log) {
    return log.find("BDA access failed") == std::string::npos && log.find("write-back failed") == std::string::npos;
}

void RunTests(AgcDriver::VulkanDevice& device) {
    constexpr std::uint32_t SamplePc = 0x48u;
    const auto valid = Run(device, WebCode, Format8888UNorm, ValidSelector);
    Require(Clean(valid.log) && Reads(valid.word, FirstTexel), "descriptor web faults: a lane selecting the first arm faulted or did not read its texture:\n" + valid.log);
    const auto other = Run(device, WebCode, Format8888UNorm, SecondSelector);
    Require(Clean(other.log) && Reads(other.word, SecondTexel), "descriptor web faults: a lane selecting the second arm faulted or did not read its texture:\n" + other.log);
    const auto folded = Run(device, WebCode, Format8888UNorm, FoldedSelector);
    Require(Faulted(folded.log, SamplePc), "descriptor web faults: a lane on the folded path did not fault at the read:\n" + folded.log);
    const auto foldedNoLanes = Run(device, NoLaneWebCode, Format8888UNorm, FoldedSelector);
    Require(Clean(foldedNoLanes.log) && foldedNoLanes.word == Untouched, "descriptor web faults: the folded path faulted or wrote with no lane enabled:\n" + foldedNoLanes.log);

    const auto bufferValid = Run(device, BufferDataWebCode, Format8888UNorm, ValidSelector);
    Require(Clean(bufferValid.log) && Reads(bufferValid.word, FirstTexel), "descriptor web faults: an unselected buffer-data arm changed the valid texture read:\n" + bufferValid.log);
    const auto bufferOther = Run(device, BufferDataWebCode, Format8888UNorm, SecondSelector);
    Require(Clean(bufferOther.log) && Reads(bufferOther.word, SecondTexel), "descriptor web faults: a buffer-data arm changed the second texture read:\n" + bufferOther.log);
    const auto bufferFolded = Run(device, BufferDataWebCode, Format8888UNorm, BufferDataSelector);
    Require(Faulted(bufferFolded.log, 0x50u), "descriptor web faults: an enabled lane selecting a buffer-data descriptor did not fault at the read:\n" + bufferFolded.log);
    const auto bufferDisabled = Run(device, BufferDataNoLaneWebCode, Format8888UNorm, BufferDataSelector);
    Require(Clean(bufferDisabled.log) && bufferDisabled.word == Untouched, "descriptor web faults: a buffer-data descriptor faulted or wrote with no enabled lane:\n" + bufferDisabled.log);

    const auto samplerBufferValid = Run(device, SamplerBufferDataWebCode, Format8888UNorm, ValidSelector);
    Require(Clean(samplerBufferValid.log) && Reads(samplerBufferValid.word, FirstTexel), "descriptor web faults: an unselected buffer-data sampler changed the first texture read:\n" + samplerBufferValid.log);
    const auto samplerBufferOther = Run(device, SamplerBufferDataWebCode, Format8888UNorm, SecondSelector);
    Require(Clean(samplerBufferOther.log) && Reads(samplerBufferOther.word, SecondTexel), "descriptor web faults: a buffer-data sampler changed the second texture read:\n" + samplerBufferOther.log);
    const auto samplerBufferFolded = Run(device, SamplerBufferDataWebCode, Format8888UNorm, BufferDataSelector);
    Require(Faulted(samplerBufferFolded.log, 0x50u), "descriptor web faults: an enabled lane selecting a buffer-data sampler did not fault at the read:\n" + samplerBufferFolded.log);
    const auto samplerBufferDisabled = Run(device, SamplerBufferDataNoLaneWebCode, Format8888UNorm, BufferDataSelector);
    Require(Clean(samplerBufferDisabled.log) && samplerBufferDisabled.word == Untouched, "descriptor web faults: a buffer-data sampler faulted or wrote with no enabled lane:\n" + samplerBufferDisabled.log);

    const auto unselected = Run(device, WebCode, UndefinedFormat, ValidSelector);
    Require(Clean(unselected.log) && Reads(unselected.word, FirstTexel), "descriptor web faults: an undefined arm that no lane selects faulted or changed the selected arm's read:\n" + unselected.log);
    const auto selected = Run(device, WebCode, UndefinedFormat, SecondSelector);
    Require(Faulted(selected.log, SamplePc), "descriptor web faults: a lane selecting an undefined arm did not fault at the read:\n" + selected.log);
    const auto selectedNoLanes = Run(device, NoLaneWebCode, UndefinedFormat, SecondSelector);
    Require(Clean(selectedNoLanes.log) && selectedNoLanes.word == Untouched, "descriptor web faults: an undefined arm faulted or wrote with no lane enabled:\n" + selectedNoLanes.log);

    auto wholeQuad = WebCode;
    wholeQuad[17] = 0xbe8e0a7eu;
    const auto wholeQuadValid = Run(device, wholeQuad, Format8888UNorm, ValidSelector);
    Require(Clean(wholeQuadValid.log) && Reads(wholeQuadValid.word, FirstTexel), "descriptor web faults: an unselected whole-quad mask changed the valid arm's read:\n" + wholeQuadValid.log);
    const auto wholeQuadFolded = Run(device, wholeQuad, Format8888UNorm, FoldedSelector);
    Require(Faulted(wholeQuadFolded.log, SamplePc), "descriptor web faults: a selected whole-quad mask did not fault at the read:\n" + wholeQuadFolded.log);
    auto wholeQuadNoLanes = NoLaneWebCode;
    wholeQuadNoLanes[17] = 0xbe8e0a7eu;
    const auto wholeQuadDisabled = Run(device, wholeQuadNoLanes, Format8888UNorm, FoldedSelector);
    Require(Clean(wholeQuadDisabled.log) && wholeQuadDisabled.word == Untouched, "descriptor web faults: a whole-quad mask faulted or wrote with no lane enabled:\n" + wholeQuadDisabled.log);

    constexpr std::uint32_t TableSamplePc = 0xb0u;
    const auto tableValid = Run(device, TableWebCode, Format8888UNorm, ValidSelector, true);
    Require(tableValid.imageTable && !tableValid.addressTable, "descriptor web faults: the mixed shader does not bind an image table without a BDA address table");
    Require(Clean(tableValid.log) && tableValid.word == Untouched, "descriptor web faults: with an image table and no guest write, a lane selecting the first arm faulted:\n" + tableValid.log);
    const auto tableFolded = Run(device, TableWebCode, Format8888UNorm, FoldedSelector, true);
    Require(Faulted(tableFolded.log, TableSamplePc), "descriptor web faults: with an image table and no poisoned record, a lane on the folded path did not fault at the read:\n" + tableFolded.log);
    const auto tableUnselected = Run(device, TableWebCode, UndefinedFormat, ValidSelector, true);
    Require(Clean(tableUnselected.log) && tableUnselected.word == Untouched, "descriptor web faults: with an image table and no guest write, an undefined arm that no lane selects faulted:\n" + tableUnselected.log);
    const auto tableSelected = Run(device, TableWebCode, UndefinedFormat, SecondSelector, true);
    Require(Faulted(tableSelected.log, TableSamplePc), "descriptor web faults: with an image table and no poisoned record, a lane selecting an undefined arm did not fault at the read:\n" + tableSelected.log);
    const auto tableNoLanes = Run(device, TableNoLaneWebCode, UndefinedFormat, SecondSelector, true);
    Require(Clean(tableNoLanes.log) && tableNoLanes.word == Untouched, "descriptor web faults: with an image table, an undefined arm faulted with no lane enabled:\n" + tableNoLanes.log);

    constexpr std::uint32_t LaneIndexSamplePc = 0xa8u;
    const auto laneValid = Run(device, LaneIndexWebCode, Format8888UNorm, ValidSelector);
    Require(Clean(laneValid.log) && Reads(laneValid.word, FirstTexel), "descriptor web faults: with a lane-index path, a lane selecting the first arm faulted or did not read its texture:\n" + laneValid.log);
    const auto laneOther = Run(device, LaneIndexWebCode, Format8888UNorm, SecondSelector);
    Require(Clean(laneOther.log) && Reads(laneOther.word, SecondTexel), "descriptor web faults: with a lane-index path, a lane selecting the second arm faulted or did not read its texture:\n" + laneOther.log);
    const auto laneFolded = Run(device, LaneIndexWebCode, Format8888UNorm, FoldedSelector);
    Require(Faulted(laneFolded.log, LaneIndexSamplePc), "descriptor web faults: a lane on the lane-index path did not fault at the read:\n" + laneFolded.log);
    const auto laneFoldedNoLanes = Run(device, NoLaneLaneIndexWebCode, Format8888UNorm, FoldedSelector);
    Require(Clean(laneFoldedNoLanes.log) && laneFoldedNoLanes.word == Untouched, "descriptor web faults: the lane-index path faulted or wrote with no lane enabled:\n" + laneFoldedNoLanes.log);
}

void TestPointers(AgcDriver::VulkanDevice& device, std::span<const std::uint32_t> code, std::span<const PointerPath> paths) {
    const std::uint32_t everyPath = (1u << paths.size()) - 1u;
    for (std::uint32_t path = 0; path < paths.size(); path++) {
        const auto& taken = paths[path];
        const auto name = "descriptor web faults: path " + std::to_string(path) + " of " + std::to_string(paths.size()) + ", each loading its T# through its own pointer,";
        const auto mapped = RunPointers(device, code, taken.selector, 0u);
        Require(Clean(mapped.log) && Reads(mapped.word, taken.texel), name + " faulted or did not read its texture:\n" + mapped.log);
        const auto othersNull = RunPointers(device, code, taken.selector, everyPath & ~(1u << path));
        Require(Clean(othersNull.log) && Reads(othersNull.word, taken.texel), name + " faulted or did not read its texture while the pointers of the paths it does not take are null:\n" + othersNull.log);
        const auto ownNull = RunPointers(device, code, taken.selector, 1u << path);
        Require(Faulted(ownNull.log, taken.loadPc, UnmappedReason) && ownNull.word == Untouched, name + " did not fault at its load through a null pointer, or wrote:\n" + ownNull.log);
    }
}

void TestDefaultPointer(AgcDriver::VulkanDevice& device) {
    constexpr std::uint32_t SkipSelector = 0;
    constexpr std::uint32_t DefaultSelector = 1;
    constexpr std::uint32_t OverrideSelector = 2;
    constexpr std::uint32_t DefaultNull = 1;
    constexpr std::uint32_t OverrideNull = 2;
    const auto kept = RunPointers(device, DefaultPointerCode, DefaultSelector, OverrideNull);
    Require(Clean(kept.log) && Reads(kept.word, FirstTexel), "descriptor web faults: a default T# faulted or did not read its texture while the pointer of the skipped override is null:\n" + kept.log);
    const auto overridden = RunPointers(device, DefaultPointerCode, OverrideSelector, 0u);
    Require(Clean(overridden.log) && Reads(overridden.word, SecondTexel), "descriptor web faults: an overriding T# faulted or did not read its texture:\n" + overridden.log);
    const auto skipped = RunPointers(device, DefaultPointerCode, SkipSelector, DefaultNull);
    Require(Clean(skipped.log) && skipped.word == Untouched, "descriptor web faults: a default T# loaded through a null pointer faulted though its read is skipped:\n" + skipped.log);
    const auto unmapped = RunPointers(device, DefaultPointerCode, DefaultSelector, DefaultNull);
    Require(Faulted(unmapped.log, 0x2cu, UnmappedReason) && unmapped.word == Untouched, "descriptor web faults: a default T# did not fault at its load through a null pointer, or wrote:\n" + unmapped.log);
}

void TestReloadedPointer(AgcDriver::VulkanDevice& device) {
    constexpr std::uint32_t DefaultSelector = 0;
    constexpr std::uint32_t ReloadSelector = 3;
    constexpr std::uint32_t DefaultNull = 1;
    constexpr std::uint32_t OthersNull = 6;
    constexpr std::uint32_t FirstLoadPc = 0x2cu;
    constexpr std::uint32_t RepeatedLoadPc = 0x44u;
    for (const auto selector : {DefaultSelector, ReloadSelector}) {
        const auto name = "descriptor web faults: a T# loaded before the paths" + std::string(selector == ReloadSelector ? " and again in one" : "");
        const auto kept = RunPointers(device, TwoReadPointerCode, selector, OthersNull);
        Require(Clean(kept.log) && Reads(kept.word, FirstTexel), name + " faulted or did not read its texture while the pointers of the other paths are null:\n" + kept.log);
        const auto unmapped = RunPointers(device, TwoReadPointerCode, selector, DefaultNull);
        Require((Faulted(unmapped.log, FirstLoadPc, UnmappedReason) || Faulted(unmapped.log, RepeatedLoadPc, UnmappedReason)) && unmapped.word == Untouched, name + " did not fault at its load through a null pointer, or wrote:\n" + unmapped.log);
    }
}

void TestStorePointer(AgcDriver::VulkanDevice& device) {
    constexpr std::uint32_t StoreSelector = 0;
    constexpr std::uint32_t NoLaneSelector = 1;
    constexpr std::uint32_t StoreNull = 1;
    const auto stored = RunPointers(device, StorePointerCode, StoreSelector, 0u);
    Require(Clean(stored.log) && Reads(stored.word, FirstTexel), "descriptor web faults: a storage T# loaded on one path faulted:\n" + stored.log);
    const auto noLanes = RunPointers(device, StorePointerCode, NoLaneSelector, StoreNull);
    Require(Clean(noLanes.log) && Reads(noLanes.word, FirstTexel), "descriptor web faults: a store with no lane enabled faulted for the null pointer of the path not taken:\n" + noLanes.log);
    const auto unmapped = RunPointers(device, StorePointerCode, StoreSelector, StoreNull);
    Require(Faulted(unmapped.log, 0x4cu, UnmappedReason) && unmapped.word == Untouched, "descriptor web faults: a storage T# did not fault at its load through a null pointer, or the shader went on:\n" + unmapped.log);
}

void RunPointerTests(AgcDriver::VulkanDevice& device) {
    TestPointers(device, TwoPointerCode, std::array{PointerPath{ValidSelector, FirstTexel, 0x40u}, PointerPath{SecondSelector, SecondTexel, 0x34u}});
    TestPointers(device, ThreePointerCode, std::array{PointerPath{ValidSelector, FirstTexel, 0x58u}, PointerPath{SecondSelector, SecondTexel, 0x48u}, PointerPath{FoldedSelector, ThirdTexel, 0x3cu}});
    TestDefaultPointer(device);
    TestReloadedPointer(device);
    TestStorePointer(device);
    TestPointers(device, LaneSamplerPointerCode, std::array{PointerPath{ValidSelector, FirstTexel, 0x4cu}, PointerPath{SecondSelector, FirstTexel, 0x38u}});
    TestPointers(device, WaterfallPointerCode, std::array{PointerPath{ValidSelector, FirstTexel, 0x38u}, PointerPath{SecondSelector, SecondTexel, 0x6cu}});
}

}

int main() {
    try {
        const auto device = OpenVulkanTestDevice();
        if (!device) return VulkanTestSkipped;
        RunTests(*device);
        RunPointerTests(*device);
        std::puts("descriptor web fault tests passed");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
